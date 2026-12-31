#!/usr/bin/env python3
"""EXP-017: where in the liver will the cancer come back? The clean scan after treatment, before the recurrence is visible.

  features  GPU. For every pair: EXP-016's encoder reads the LAST scan (aligned onto the new one; the new scan is never read) and gives
            768 numbers for each sampled place of the liver: the centre of every new tumour, up to 8 more places inside it, and random
            liver places. Plus distances (mm) to the places where cancer is gone / still visible (memory map), depth in the liver,
            position in the liver, darkness. One file per pair.
            The encoder is the one after the PRACTICE step, which never saw a tumour label. The encoder after the tumour training has
            learned from these same patients, so a five-fold test on them would look too good.
  learn     Small networks (one hidden layer) that rank tumour places above random places of the same liver. First all training pairs
            with a new tumour, then the recurrence pairs. Five-fold over the training + validation patients with a recurrence (a patient
            in the tested fifth is left out of BOTH steps), then one fit on all of them for the test patients.
            Methods: rule (near the place where cancer is gone), places (distances, depth, position), scan (encoder + darkness), both.
Recurrence pairs: answer = yes in recurrence_group.csv (last scan clean, liver cancer before, new tumour on the new scan). The rule needs
a known place, so the main numbers use the pairs with a "gone" place in the memory map.
Measures (mean per patient, tumour centres against random liver places): AUROC; share of tumours inside the 10 % of the liver with the
highest risk. Intervals: bootstrap over patients. All settings below were fixed before the first run; nothing is tuned.
Limits: the last scan was bent onto the new one and the liver outline is the new scan's, so the shape can carry a trace of the later scan; local = centre minus radius at most
10 mm from a gone place (EXP-016's tables measure edge to edge).
Usage: python -I risk_map.py features --project <HOPE_ROOT> --out <folder>      python -I risk_map.py learn --project ... --out ... --report <file.md>
"""
import argparse
import csv
import json
import math
import os
import sys
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "EXP-016_searcher"))
from network import Encoder  # noqa: E402
from new_model import SIDE, scale, window  # noqa: E402
FAR = 150.0                                                         # mm, "no such place in this liver"
PLACES = ("gone", "visible", "depth", "rz", "ry", "rx", "has_gone", "has_visible")


def groups(a):
    """pair -> (patient, split, kind): recurrence, or first (training pairs with a new tumour, only for the first learning step)"""
    with open(os.path.join(a.project, "outputs", "experiments", "round2", "recurrence_group.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for r in rows:
        if r["answer"] == "yes":
            out[r["pair_id"]] = (r["patient"], r["split"], "recurrence")
        elif r["split"] == "train" and int(r["new"]) > 0:
            out[r["pair_id"]] = (r["patient"], r["split"], "first")
    held = {p for p, s, _ in out.values() if s != "train"}
    return {k: v for k, v in out.items() if v[2] == "recurrence" or v[0] not in held}


# ---------------------------------------------------------------- features
def places(v, table, rng, n_random):
    """Sampled places (voxel z, y, x), the tumour each belongs to (-1 = random liver place), whether it is the centre, its radius"""
    from scipy import ndimage as nd
    from scipy.spatial import cKDTree
    memory, lab, liver = v[2], v[3], v[4] > 0
    pts, owner, centre, radius = [], [], [], []
    inside = np.argwhere(lab == 1)
    for i, (z, y, x, r, k) in enumerate(table):
        if k != 1:
            continue
        c = np.array([z, y, x])
        pts.append(c), owner.append(i), centre.append(1), radius.append(r)
        near = inside[((inside - c) ** 2).sum(1) <= max(r, 1.0) ** 2]
        for q in near[rng.permutation(len(near))[:8]]:
            pts.append(q), owner.append(i), centre.append(0), radius.append(r)
    free = np.argwhere(liver & (lab == 0))
    for q in free[rng.permutation(len(free))[:n_random]]:
        pts.append(q), owner.append(-1), centre.append(0), radius.append(0)
    pts = np.array(pts, np.float32)
    out = {}
    for name, mark in (("gone", 2), ("visible", 1)):
        m = np.argwhere(memory == mark)
        out[name] = np.minimum(cKDTree(m).query(pts)[0], FAR) if len(m) else np.full(len(pts), FAR)
        out["has_" + name] = np.full(len(pts), float(len(m) > 0))
    box = np.argwhere(liver)
    lo, hi = box.min(0), box.max(0) + 1
    cut = tuple(slice(max(l - 1, 0), h + 1) for l, h in zip(lo, hi))
    depth = nd.distance_transform_edt(liver[cut][::2, ::2, ::2]) * 2
    q = np.clip((pts - [s.start for s in cut]).astype(int) // 2, 0, np.array(depth.shape) - 1)
    out["depth"] = depth[tuple(q.T)]
    for j, name in enumerate(("rz", "ry", "rx")):
        out[name] = (pts[:, j] - lo[j]) / (hi[j] - lo[j])
    hu = v[1].astype(np.float32) * (400 / 255) - 200                # the last scan only
    soft = nd.uniform_filter(hu, 5)
    out["dark"] = soft[tuple(pts.astype(int).T)] - np.median(hu[liver])
    return pts, np.array(owner), np.array(centre), np.array(radius), out


@torch.no_grad()
def read(net, vol, pts, dev, batch):
    """Encoder values of the last scan at the places: each place is read in the window whose middle is nearest to it."""
    size = vol.shape[1:]
    n = [max(1, math.ceil((s - SIDE) / (SIDE // 2)) + 1) for s in size]
    corners = np.array([[int(round(k * max(s - SIDE, 0) / max(m - 1, 1))) for k, s, m in zip(q, size, n)] for q in np.ndindex(*n)])
    own = np.abs(pts[:, None] - (corners[None] + SIDE / 2 - 0.5)).max(2).argmin(1)
    out = np.zeros((len(pts), 64 + 128 + 256 + 320), np.float16)
    used = np.unique(own)
    for i in range(0, len(used), batch):
        w = used[i:i + batch]
        x = torch.from_numpy(np.stack([window(vol, corners[k], (1,)) for k in w])).to(dev)
        with torch.autocast(dev.type, enabled=dev.type == "cuda"):
            f = net(scale(x))[1:]
        for j, k in enumerate(w):
            s = np.flatnonzero(own == k)
            g = torch.from_numpy(((2 * (pts[s] - corners[k]) + 1) / SIDE - 1)[:, ::-1].copy()).float().to(dev)[None, :, None, None]
            v = [F.grid_sample(t[j:j + 1].float(), g, mode="bilinear", padding_mode="border", align_corners=False)[0, :, :, 0, 0] for t in f]
            out[s] = torch.cat(v).T.cpu().numpy().astype(np.float16)
    return out


def features(a, dev):
    import blosc2
    torch.manual_seed(0)
    R = os.path.join(a.project, "outputs", "experiments", "round2")
    os.makedirs(os.path.join(a.out, "features"), exist_ok=True)
    net = Encoder()
    w = torch.load(os.path.join(a.project, "checkpoints", "EXP-016-practice", "model.pt"), map_location="cpu", weights_only=True)
    net.load_state_dict({k[len("encoder."):]: v for k, v in w.items() if k.startswith("encoder.")})
    net.to(dev).eval()
    todo = sorted(groups(a))
    todo = a.only if a.only else todo
    t0, made = time.time(), 0
    print("%d pairs, encoder after the practice step (no tumour labels)" % len(todo), flush=True)
    for i, p in enumerate(todo, 1):
        f = os.path.join(a.out, "features", p + ".npz")
        if os.path.exists(f):
            continue
        v = blosc2.open(os.path.join(R, "cache", p + ".b2nd"), mode="r")[:]
        pts, owner, centre, radius, d = places(v, np.load(os.path.join(R, "cache", p + ".npy")), np.random.default_rng([0, i]), a.random)
        x = read(net, v, pts, dev, a.batch)
        if not np.isfinite(x).all():
            raise SystemExit("STOP: values that are not numbers (pair %d of the list)" % i)
        with open(f + ".part", "wb") as h:
            np.savez(h, x=x, owner=owner, centre=centre, radius=radius, **d)
        os.replace(f + ".part", f)
        made += 1
        if made % 50 == 0:
            print("  %d / %d pairs, %.1f min" % (i, len(todo), (time.time() - t0) / 60), flush=True)
    print("features ready: %d pairs, %d made now, %.1f min" % (len(todo), made, (time.time() - t0) / 60), flush=True)


# ---------------------------------------------------------------- learning
def auc(p, n):
    n = np.sort(n)
    return float(np.mean((np.searchsorted(n, p, "left") + np.searchsorted(n, p, "right")) / (2 * len(n))))


class Small(nn.Module):
    def __init__(self, k):
        super().__init__()
        self.f = nn.Sequential(nn.Linear(k, 32), nn.GELU(), nn.Dropout(0.3), nn.Linear(32, 1))

    def forward(self, x):
        return self.f(x)[..., 0]


def table_of(d, basis):
    """Inputs of one pair: places (distances as logarithms) and scan (encoder values reduced to 32 directions, darkness)"""
    mean, sd, turn, dark = basis
    pl = np.stack([np.log1p(d["gone"]) - 3, np.log1p(d["visible"]) - 3, d["depth"] / 20 - 1, d["rz"] * 2 - 1, d["ry"] * 2 - 1, d["rx"] * 2 - 1,
                   d["has_gone"], d["has_visible"]], 1)
    sc = np.concatenate([((d["x"].astype(np.float32) - mean) / sd) @ turn, np.clip(d["dark"][:, None] / dark, -4, 4)], 1)
    return {"places": pl.astype(np.float32), "scan": sc.astype(np.float32), "both": np.concatenate([pl, sc], 1).astype(np.float32)}


def basis_of(pairs, rng, k=32):
    """Standardising and the 32 main directions, from random liver places of the learning patients only"""
    x = np.concatenate([d["x"][(s := np.flatnonzero(d["owner"] < 0))[rng.permutation(len(s))[:40]]] for d in pairs]).astype(np.float32)
    dark = np.concatenate([d["dark"][d["owner"] < 0] for d in pairs]).std()
    mean, sd = x.mean(0), x.std(0) + 1e-3
    _, s, vt = np.linalg.svd((x - mean) / sd, full_matrices=False)
    k = min(k, len(s))
    return mean, sd, (vt[:k] / (s[:k, None] / math.sqrt(len(x)) + 1e-3)).T, float(dark) + 1e-3


def fit(first, main, what, basis, dev, seed, steps):
    """steps[0] steps on all learning pairs, then steps[1] steps on the recurrence pairs only; every patient counts the same"""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)

    def prepared(pairs):
        by = {}
        for d in pairs:
            x, pos = table_of(d, basis)[what], d["owner"] >= 0
            by.setdefault(d["patient"], []).append((torch.from_numpy(x[pos]).to(dev), torch.from_numpy(x[~pos]).to(dev)))
        return list(by.values())
    net = Small(table_of(main[0], basis)[what].shape[1]).to(dev)
    for data, n, lr in ((prepared(first + main), steps[0], 1e-3), (prepared(main), steps[1], 3e-4)):
        opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=0.1)
        for step in range(n):
            loss = 0
            for i in rng.integers(len(data), size=16):
                p, q = data[i][rng.integers(len(data[i]))]
                p, q = p[torch.randint(len(p), (16,), device=dev)], q[torch.randint(len(q), (64,), device=dev)]
                loss = loss + F.softplus(net(q)[None] - net(p)[:, None]).mean() / 16
            opt.zero_grad()
            loss.backward()
            opt.step()
    return net.eval()


@torch.no_grad()
def scores(nets, d, what, basis, dev):
    x = torch.from_numpy(table_of(d, basis)[what]).to(dev)
    return torch.stack([n(x) for n in nets]).mean(0).cpu().numpy()


def measure(d, s):
    """rows (tumour, AUROC, inside the riskiest 10 %, local) of one pair"""
    rnd, c = d["owner"] < 0, d["centre"] == 1
    limit = np.quantile(s[rnd], 0.9)
    return [(auc(s[i:i + 1], s[rnd]), float(s[i] > limit), bool(d["gone"][i] - d["radius"][i] <= 10)) for i in np.flatnonzero(c)]


METHODS = ("rule", "places", "scan", "both")
NAMES = {"rule": "Simple rule: near the place where cancer was", "places": "Learned from the places only (no scan)", "scan": "Learned from the scan only (no memory map)",
         "both": "Risk map: scan + memory map"}


def learn(a, dev):
    G = groups(a)
    D = {}
    for p, (patient, split, kind) in G.items():
        f = os.path.join(a.out, "features", p + ".npz")
        if not os.path.exists(f):
            if a.only is None:
                raise SystemExit("STOP: features are missing; run the features step first")
            continue
        with np.load(f) as z:
            d = {k: z[k] for k in z.files}
        d.update(patient=patient, split=split, kind=kind, pair=p)
        if (d["centre"] == 1).any():
            D[p] = d
    rec = [d for d in D.values() if d["kind"] == "recurrence"]
    first = [d for d in D.values() if d["kind"] == "first"]
    dev_set, test = [d for d in rec if d["split"] != "test"], [d for d in rec if d["split"] == "test"]
    print("recurrence pairs: training + validation %d (%d with a gone place), test %d (%d); pairs for the first step %d" % (
        len(dev_set), sum(d["has_gone"][0] > 0 for d in dev_set), len(test), sum(d["has_gone"][0] > 0 for d in test), len(first)), flush=True)
    patients = sorted({d["patient"] for d in dev_set})
    fold = dict(zip(np.random.default_rng(0).permutation(patients), np.arange(len(patients)) % a.folds))
    out, t0 = [], time.time()

    def go(fr, mn, held, where):
        basis = basis_of(fr + mn, np.random.default_rng(1))
        nets = {w: [fit(fr, mn, w, basis, dev, s, a.steps) for s in range(a.seeds)] for w in METHODS[1:]}
        for d in held:
            for m in METHODS:
                s = -d["gone"] if m == "rule" else scores(nets[m], d, m, basis, dev)
                out.extend((where, d["pair"], d["patient"], d["has_gone"][0] > 0, m) + r for r in measure(d, s))
    for k in range(a.folds):
        out_now = {p for p in patients if fold[p] == k}
        go([d for d in first if d["patient"] not in out_now], [d for d in dev_set if d["patient"] not in out_now], [d for d in dev_set if d["patient"] in out_now], "dev")
        print("  part %d of %d tested, %.1f min" % (k + 1, a.folds, (time.time() - t0) / 60), flush=True)
    if test:
        go(first, dev_set, test, "test")
    with open(os.path.join(a.out, "per_tumour.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("set", "pair_id", "patient", "has_gone", "method", "auroc", "top10", "local"))
        w.writerows(out)
    report(a, out)


def report(a, rows):
    rng = np.random.default_rng(0)

    def by_patient(where, method, col, keep):
        by = {}
        for r in rows:
            if r[0] == where and r[4] == method and keep(r):
                by.setdefault(r[2], {}).setdefault(r[1], []).append(r[col])
        return {p: float(np.mean([np.mean(v) for v in q.values()])) for p, q in by.items()}

    def text(x, sign=False):
        x = np.asarray(x)
        lo, hi = np.percentile(x[rng.integers(len(x), size=(2000, len(x)))].mean(1), [2.5, 97.5])
        return ("%+.3f (%+.3f to %+.3f)" if sign else "%.3f (%.3f to %.3f)") % (x.mean(), lo, hi), lo
    L = ["# EXP-017: where will the cancer come back?", "", "Mean per patient (95 % interval over patients); tumour centres against random places of the same liver; 0.5 = guessing.", ""]
    verdict = ""
    for where, title in (("dev", "Training + validation patients, five-fold"), ("test", "Test patients")):
        known = lambda r: r[3]  # noqa: E731
        if not by_patient(where, "rule", 5, known):
            continue
        n = len(by_patient(where, "rule", 5, known))
        L += ["## %s (%d patients with a known earlier place)" % (title, n), "", "| Method | AUROC | Tumours inside the riskiest 10 % of the liver | AUROC, local | AUROC, elsewhere |", "|---|---|---|---|---|"]
        for m in METHODS:
            loc, els = (list(by_patient(where, m, 5, lambda r, w=w: r[3] and r[7] == w).values()) for w in (True, False))
            L.append("| %s | %s | %s | %s | %s |" % (NAMES[m], text(list(by_patient(where, m, 5, known).values()))[0], text(list(by_patient(where, m, 6, known).values()))[0],
                                                  "%.3f (%d patients)" % (np.mean(loc), len(loc)) if loc else "–", "%.3f (%d patients)" % (np.mean(els), len(els)) if els else "–"))
        L += ["", "| Difference | AUROC | Inside the riskiest 10 % |", "|---|---|---|"]
        for x, y in (("both", "rule"), ("places", "rule"), ("both", "places")):
            t = []
            for col in (5, 6):
                p, q = by_patient(where, x, col, known), by_patient(where, y, col, known)
                t.append(text([p[k] - q[k] for k in p], True))
            L.append("| %s − %s | %s | %s |" % (NAMES[x], NAMES[y], t[0][0], t[1][0]))
            if where == "dev" and (x, y) == ("both", "rule"):
                verdict = "**Rule of the card (risk map − simple rule, AUROC interval above 0): %s.**" % ("met" if t[0][1] > 0 else "NOT met")
        rest = by_patient(where, "scan", 5, lambda r: not r[3])
        if rest:
            L += ["", "Without a known earlier place (%d patients), scan only: AUROC %.3f." % (len(rest), np.mean(list(rest.values())))]
        L.append("")
    L += [verdict, ""]
    s = "\n".join(L)
    for f in (os.path.join(a.out, "summary.md"), a.report):
        if f:
            with open(f, "w") as h:
                h.write(s)
    print(s)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=["features", "learn"])
    ap.add_argument("--project", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--report", default="")
    ap.add_argument("--random", type=int, default=300, help="random liver places per pair")
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--steps", type=int, nargs=2, default=[2000, 500])
    ap.add_argument("--only", nargs="*", default=None, help="tests: these pairs only")
    a = ap.parse_args()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "settings_%s.json" % a.what), "w") as f:
        json.dump({k: str(v) for k, v in vars(a).items()}, f, indent=1)
    {"features": features, "learn": learn}[a.what](a, dev)


if __name__ == "__main__":
    main()
