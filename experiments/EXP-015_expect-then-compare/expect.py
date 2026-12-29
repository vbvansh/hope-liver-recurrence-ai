#!/usr/bin/env python3
"""EXP-015, "expect, then compare": first expect how a place in the liver should look on the later scan, then look.

Uses EXP-013's stored files (work/exp013/B: later scan, aligned earlier scan, finder's spots; no new data).
--what P       the predictor (a small, action-free world model): sees the earlier scan around a place, the later scan around it
               WITHOUT the middle (24 mm cube hidden) and the days between the scans; predicts the hidden middle: expected
               brightness and uncertainty per voxel (Gaussian likelihood). Trained only on places WITHOUT a new tumour (healthy
               places and tumours that were already there), so a new tumour is something it does not expect.
               --part 1-3: trained without one third of the training patients; --no-earlier: the same without the earlier scan
               (control: is it the patient's own history?), all training patients
--what judge   EXP-013's judge (without own liver) with one more input channel in the hidden cube, two versions that differ in
               nothing else:  expect   surprise = (real - expected) / uncertainty, from predictors that have never seen the patient
                              compare  plain difference = real - earlier scan (control: the same information without a prediction)
               --seed 1-3; scores the validation pairs' spots and nnU-Net's marks (--partners) in judge.py's output format
--what alone   no judge: per spot of the validation pairs the mean darkness-surprise in the spot's ball, for the predictor, the
               predictor without earlier scan, and the plain difference -> alone/<case>.npy
Outputs: <out>/P_f1..3, P_lateronly, B_expect_s<seed>, B_compare_s<seed>, alone (DONE at the end; finished runs are skipped).
Only training patients are trained on; validation pairs are only scored; no test data. Logs: counts only.
Usage: python -I expect.py --what P --part 1   (envs/totalseg, one GPU, 24 GB)
"""
import argparse
import csv
import math
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "EXP-013_own-liver-comparison"))
import judge as J  # noqa: E402
IN, HOLE = 48, 24                       # width (mm) of what the predictor sees and of the hidden middle
A, B = 32 - IN // 2, 32 + IN // 2       # the predictor's cube inside judge.py's 64 mm cube
H0, H1 = (IN - HOLE) // 2, (IN + HOLE) // 2
SCANS, PLACES = 16, 6                    # per training step of the predictor


class Expect(nn.Module):
    """Small 3D U-Net: (N, 4, 48^3) = earlier, later with the middle hidden, hidden mask, log days -> mean, log variance (24^3)."""

    def __init__(self, w=24):
        super().__init__()
        c = lambda a, b, s=1: nn.Sequential(nn.Conv3d(a, b, 3, s, 1, bias=False), nn.GroupNorm(8, b), nn.GELU(),  # noqa: E731
                                            nn.Conv3d(b, b, 3, 1, 1, bias=False), nn.GroupNorm(8, b), nn.GELU())
        self.d0, self.d1, self.d2, self.d3 = c(4, w), c(w, 2 * w, 2), c(2 * w, 4 * w, 2), c(4 * w, 6 * w, 2)
        self.u2, self.u1, self.u0 = c(10 * w, 4 * w), c(6 * w, 2 * w), c(3 * w, w)
        self.out = nn.Conv3d(w, 2, 1)

    def forward(self, x):
        a = self.d0(x); b = self.d1(a); c = self.d2(b); d = self.d3(c)
        up = lambda t: F.interpolate(t, scale_factor=2, mode="trilinear", align_corners=False)  # noqa: E731
        c = self.u2(torch.cat([up(d), c], 1)); b = self.u1(torch.cat([up(c), b], 1)); a = self.u0(torch.cat([up(b), a], 1))
        y = self.out(a)[:, :, H0:H1, H0:H1, H0:H1].float()
        return y[:, 0], y[:, 1].clamp(-6, 2)


class Judge3(J.Judge):
    """EXP-013's judge with a third input channel."""

    def __init__(self, classes):
        super().__init__(classes)
        self.enc[0] = nn.Conv3d(3, 32, 3, 1, 1, bias=False)


def hu(x):
    return (x.float() * (400 / 255) - 200) / 100


def predictor_input(later, earlier, days, use_earlier=True):
    """uint8 (N, 64^3) cubes on the device -> network input and the hidden middle of the later scan (HU / 100)."""
    y, e = hu(later[:, A:B, A:B, A:B]), hu(earlier[:, A:B, A:B, A:B])
    hid = torch.zeros_like(y); hid[:, H0:H1, H0:H1, H0:H1] = 1
    level = (y * (1 - hid)).sum((1, 2, 3), keepdim=True) / (1 - hid).sum((1, 2, 3), keepdim=True)
    real = y[:, H0:H1, H0:H1, H0:H1]
    t = (torch.log1p(days) / 6).view(-1, 1, 1, 1).expand_as(y)
    return torch.stack([e if use_earlier else torch.zeros_like(e), y * (1 - hid) + level * hid, hid, t], 1), real


def surprise(nets, later, earlier, days, use_earlier=True):
    """(real - expected) / uncertainty in the hidden cube; several predictors: means averaged, variances averaged."""
    x, real = predictor_input(later, earlier, days, use_earlier)
    with torch.no_grad(), torch.autocast(x.device.type, enabled=x.device.type == "cuda"):
        o = [n(x) for n in nets]
    mu, var = sum(m.float() for m, _ in o) / len(o), sum(v.float().exp() for _, v in o) / len(o)
    return (real - mu) / var.sqrt()


def difference(later, earlier):
    """Plain difference in the same cube, in units of 25 HU."""
    c = slice(A + H0, A + H1)
    return (hu(later[:, c, c, c]) - hu(earlier[:, c, c, c])) / 0.25


def channel(z):
    """24^3 values -> the judge's third channel (32^3, zero outside the hidden cube)."""
    return F.pad((z.clamp(-6, 6) / 2)[:, None], [4] * 6)


def groups(cases, n):
    """Patient -> part 1..n (seed 0)."""
    names = sorted({c.group for c in cases})
    return dict(zip(names, np.random.default_rng(0).permutation(len(names)) % n + 1))


def calm_places(c):
    """Places the predictor may learn from: spots on nothing or on an old tumour, and the healthy places, far from new / unsure ones."""
    s, a = c.spots[:, :3], c.spot_answer[:, 0]
    p = np.concatenate([s[a == 0], s[a == 2], s[a == 2], c.ref.astype(np.float32)])          # old tumours twice: they are rare
    bad = c.tumours[c.tumours[:, 4] != 2]
    for t in bad:
        p = p[np.sqrt(((p - t[:3]) ** 2).sum(1)) > 18 + (3 * t[5] / 4 / math.pi) ** (1 / 3)]
    return p


def log(step, total, loss, t1, state):
    state[0] += loss
    n = max(1, total // 16)
    if step % n == 0:
        print("  step %d / %d, loss %.3f, %.2f s per step" % (step, total, state[0] / n, (time.time() - t1[0]) / n), flush=True)
        state[0], t1[0] = 0.0, time.time()


def optimiser(net, steps, lr=3e-4):
    opt = torch.optim.AdamW(net.parameters(), lr, weight_decay=0.05)
    return opt, torch.optim.lr_scheduler.LambdaLR(opt, lambda i: min(1, (i + 1) / 500) * 0.5 * (1 + math.cos(math.pi * min(1, i / steps))))


def step_with(loss, net, ema, opt, sched, scaler, step):
    opt.zero_grad(set_to_none=True)
    scaler.scale(loss).backward()
    scaler.unscale_(opt); nn.utils.clip_grad_norm_(net.parameters(), 1.0)
    scaler.step(opt); scaler.update(); sched.step()
    w = min(0.999, step / (step + 10))
    with torch.no_grad():
        for q, p in zip(ema.parameters(), net.parameters()):
            q.lerp_(p, 1 - w)


def nll(net, x, real, dev):
    with torch.autocast(dev.type, enabled=dev.type == "cuda"):
        mu, lv = net(x)
    return 0.5 * (lv + (real - mu) ** 2 * torch.exp(-lv)).mean()


def train_predictor(tr, held, a, out, dev):
    torch.manual_seed(a.part)
    net, ema = Expect().to(dev), Expect().to(dev)
    ema.load_state_dict(net.state_dict())
    opt, sched = optimiser(net, a.steps)
    scaler = torch.amp.GradScaler(enabled=dev.type == "cuda")
    places = {c.id: calm_places(c) for c in tr + held}
    tr, held = [c for c in tr if len(places[c.id]) > 5], [c for c in held if len(places[c.id]) > 5]

    def make(seq, pool, scans, jitter=4):
        r = np.random.default_rng(seq)
        pick = [pool[i] for i in r.choice(len(pool), scans, replace=len(pool) < scans)]
        L, E, D = [], [], []
        for c in pick:
            q = places[c.id][r.integers(0, len(places[c.id]), PLACES)] + r.integers(-jitter, jitter + 1, (PLACES, 3))
            L.append(J.cut(c.scan, q)); E.append(J.cut(c.earlier, q)); D += [c.days] * PLACES
        return np.concatenate(L), np.concatenate(E), np.array(D, np.float32)

    seeds, pool, t1, state = np.random.SeedSequence(100 + a.part), ThreadPoolExecutor(6), [time.time()], [0.0]
    queue = [pool.submit(make, s, tr, SCANS) for s in seeds.spawn(8)]
    for step in range(1, a.steps + 1):
        l, e, d = (torch.from_numpy(v).to(dev, non_blocking=True) for v in queue.pop(0).result())
        queue.append(pool.submit(make, seeds.spawn(1)[0], tr, SCANS))
        x, real = predictor_input(l, e, d, not a.no_earlier)
        f = [i + 2 for i in range(3) if torch.rand(1).item() < 0.5]                          # same flip for input and answer
        if f:
            x, real = torch.flip(x, f), torch.flip(real, [i - 1 for i in f])
        loss = nll(net, x, real, dev)
        step_with(loss, net, ema, opt, sched, scaler, step)
        log(step, a.steps, loss.item(), t1, state)
    pool.shutdown(wait=True, cancel_futures=True)
    ema.eval()
    v, z = [], []
    for s in np.random.SeedSequence(7).spawn(20 if not a.limit else 2):                      # calm places of patients it has not seen
        l, e, d = (torch.from_numpy(q).to(dev) for q in make(s, held, SCANS, 0))
        x, real = predictor_input(l, e, d, not a.no_earlier)
        with torch.no_grad():
            v.append(nll(ema, x, real, dev).item())
        z.append(surprise([ema], l, e, d, not a.no_earlier).float().std().item())
    print("held-out calm places: likelihood loss %.3f, spread of the surprise %.2f (1 = well calibrated)" % (np.mean(v), np.mean(z)))
    torch.save({"model": ema.state_dict(), "part": a.part, "earlier": not a.no_earlier, "steps": a.steps}, os.path.join(out, "model.pt"))


def load_predictors(folder, names, dev, earlier=True):
    nets = []
    for n in names:
        if not os.path.exists(os.path.join(folder, n, "DONE")):
            raise SystemExit("STOP: predictor %s is not trained" % n)
        s = torch.load(os.path.join(folder, n, "model.pt"), map_location=dev, weights_only=True)
        if s["earlier"] != earlier:
            raise SystemExit("STOP: %s is another kind of predictor" % n)
        m = Expect().to(dev); m.load_state_dict(s["model"])
        nets.append(m.eval())
    return nets


def third(kind, nets, later, earlier, days):
    return channel(surprise(nets, later, earlier, days) if kind == "expect" else difference(later, earlier))


def judge_input(kind, nets_of_scan, later, earlier, days, scan):
    """Two views + third channel for the later scan; the earlier scan gets an empty third channel."""
    if kind == "expect":
        x = torch.empty(len(later), 1, 32, 32, 32, device=later.device)
        which = [id(nets_of_scan[s][0]) for s in scan.tolist()]
        for key in set(which):                                          # places that share the same predictors together
            m = torch.tensor([w == key for w in which], device=later.device)
            nets = next(n for n in nets_of_scan if id(n[0]) == key)
            x[m] = third(kind, nets, later[m], earlier[m], days[m])
    else:
        x = third(kind, None, later, earlier, days)
    s, e = J.two_scales(later), J.two_scales(earlier)
    return torch.cat([s, x], 1), torch.cat([e, torch.zeros_like(x)], 1)


@torch.no_grad()
def predict(net, kind, nets, c, pts, dev, classes, chunk=150):
    if not len(pts):
        return np.zeros((0, classes), np.float32)
    out = []
    for i in range(0, len(pts), chunk):
        l, e = (torch.from_numpy(J.cut(v, pts[i:i + chunk])).to(dev) for v in (c.scan, c.earlier))
        z = torch.zeros(len(l), dtype=torch.long, device=dev)
        s, o = judge_input(kind, [nets], l, e, torch.full((len(l),), c.days, device=dev), z)
        p = 0
        for d in ([], [4], [3], [3, 4]):
            f = (lambda x: x) if not d else (lambda x: torch.flip(x, d))
            with torch.autocast(dev.type, enabled=dev.type == "cuda"):
                y = net(f(s), None, f(o), z)
            p = p + y.float().softmax(1) / 4
        out.append(p.cpu().numpy())
    return np.concatenate(out)


def train_judge(tr, va, a, out, dev, root):
    torch.manual_seed(a.seed); g = torch.Generator().manual_seed(a.seed)
    k, nets = J.CLASSES["B"], None
    if a.kind == "expect":
        nets = load_predictors(root, ["P_f1", "P_f2", "P_f3"], dev)
    part = groups(tr, 3)
    tr = [c for c in tr if len(c.neg) or len(c.tumours)]
    net, ema = Judge3(k).to(dev), Judge3(k).to(dev)
    ema.load_state_dict(net.state_dict())
    opt, sched = optimiser(net, a.steps)
    scaler = torch.amp.GradScaler(enabled=dev.type == "cuda")
    with_t = [i for i, c in enumerate(tr) if (c.tumours[:, 4] == 1).any()]

    def make(seq):                                                       # as judge.py: 16 scans x 10 spots, half with a new tumour
        r = np.random.default_rng(seq)
        half = r.choice(with_t, J.N_SCAN // 2, replace=len(with_t) < J.N_SCAN // 2)
        pick = [tr[i] for i in [*half, *r.choice(len(tr), J.N_SCAN - len(half), replace=len(tr) < J.N_SCAN)]]
        pts = [J.draw(c, "B", r) for c in pick]
        L, E, D, scan, cls = [], [], [], [], []
        for i, (c, (p, y, _)) in enumerate(zip(pick, pts)):
            q = p + r.integers(-2, 3, p.shape)
            L.append(J.cut(c.scan, q)); E.append(J.cut(c.earlier, q))
            D += [c.days] * len(y); scan += [i] * len(y); cls += y
        return pick, pts, np.concatenate(L), np.concatenate(E), np.array(D, np.float32), np.array(scan), np.array(cls)

    seeds, pool, t1, state = np.random.SeedSequence(a.seed), ThreadPoolExecutor(6), [time.time()], [0.0]
    queue = [pool.submit(make, s) for s in seeds.spawn(8)]
    for step in range(1, a.steps + 1):
        pick, pts, *b = queue.pop(0).result()
        queue.append(pool.submit(make, seeds.spawn(1)[0]))
        l, e, d, scan, y = (torch.from_numpy(v).to(dev, non_blocking=True) for v in b)
        s, o = judge_input(a.kind, [[nets[part[c.group] - 1]] for c in pick] if nets else None, l, e, d, scan)   # never seen the patient
        net.train()
        s, _, o = J.augment(s, None, o, scan, g)
        with torch.autocast(dev.type, enabled=dev.type == "cuda"):
            q = net(s, None, o, scan)
            loss = F.cross_entropy(q.float(), y)
        step_with(loss, net, ema, opt, sched, scaler, step)
        prob, j = (1 - q.detach().float().softmax(1)[:, 0]).cpu().numpy(), 0
        for c, (_, cl, idx) in zip(pick, pts):                           # harder spots are drawn more often (judge.py)
            for i in idx:
                if i >= 0:
                    c.hard[i] = prob[j]
                j += 1
        log(step, a.steps, loss.item(), t1, state)
    pool.shutdown(wait=True, cancel_futures=True)
    torch.save({"model": ema.state_dict(), "kind": a.kind, "seed": a.seed, "steps": a.steps}, os.path.join(out, "model.pt"))
    ema.eval()
    partners = [p.split("=", 1) for p in a.partners]
    for d in ["spots"] + ["marks_" + n for n, _ in partners]:
        os.makedirs(os.path.join(out, d), exist_ok=True)
    for c in va:
        np.save(os.path.join(out, "spots", c.id + ".npy"), predict(ema, a.kind, nets, c, c.spots[:, :3], dev, k))
        for n, folder in partners:
            if c.id in J.partner_cases(folder):
                ids, pts = J.marks_of(folder, c.id, c.offset)
                np.savez(os.path.join(out, "marks_" + n, c.id + ".npz"), ids=ids, prob=predict(ema, a.kind, nets, c, pts, dev, k))
    print("scored %d validation pairs" % len(va))


@torch.no_grad()
def alone(va, out, dev, root, chunk=100):
    full, late = load_predictors(root, ["P_f1", "P_f2", "P_f3"], dev), load_predictors(root, ["P_lateronly"], dev, False)
    g = torch.stack(torch.meshgrid(*[torch.arange(HOLE, device=dev) - HOLE // 2] * 3, indexing="ij"), -1).float().norm(dim=-1)
    for c in va:
        r = []
        for i in range(0, len(c.spots), chunk):
            p = c.spots[i:i + chunk]
            l, e = (torch.from_numpy(J.cut(v, p[:, :3])).to(dev) for v in (c.scan, c.earlier))
            d = torch.full((len(l),), c.days, device=dev)
            ball = (g[None] <= torch.from_numpy(p[:, 3]).to(dev).view(-1, 1, 1, 1)).float()
            mean = lambda z: -(z * ball).sum((1, 2, 3)) / ball.sum((1, 2, 3))  # noqa: E731   (positive = darker than expected)
            r.append(torch.stack([mean(surprise(full, l, e, d)), mean(surprise(late, l, e, d, False)), mean(difference(l, e))], 1).cpu().numpy())
        np.save(os.path.join(out, c.id + ".npy"), np.concatenate(r) if r else np.zeros((0, 3), np.float32))
    print("surprise alone: %d validation pairs" % len(va))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--what", required=True, choices=["P", "judge", "alone"])
    ap.add_argument("--part", type=int, default=0, help="P: third of the training patients left out (0 = none)")
    ap.add_argument("--no-earlier", action="store_true")
    ap.add_argument("--kind", choices=["expect", "compare"])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--out", default=None, help="default <project>/checkpoints/EXP-015")
    ap.add_argument("--partners", nargs="*", default=[])
    ap.add_argument("--steps", type=int, default=0, help="default: P 8000, judge 12000 (as EXP-013)")
    ap.add_argument("--limit", type=int, default=0, help="only N training and N validation pairs (tests)")
    a = ap.parse_args()
    a.steps = a.steps or (8000 if a.what == "P" else 12000)
    root = a.out or os.path.join(a.project, "checkpoints", "EXP-015")
    if (a.what == "judge") != bool(a.kind) or a.no_earlier and a.part or a.part not in (0, 1, 2, 3) or a.what == "P" and not (a.part or a.no_earlier):
        raise SystemExit("STOP: wrong combination of options")
    name = {"P": "P_lateronly" if a.no_earlier else "P_f%d" % a.part, "judge": "B_%s_s%d" % (a.kind, a.seed), "alone": "alone"}[a.what]
    out = os.path.join(root, name)
    if os.path.exists(os.path.join(out, "DONE")):
        print("already done"); return
    os.makedirs(out, exist_ok=True)
    src = os.path.join(a.project, "work", "exp013", "B")
    lists = os.path.join(a.project, "outputs", "experiments")
    rd = lambda *q: list(csv.DictReader(open(os.path.join(lists, *q, "manifest.csv"))))  # noqa: E731
    ids = {s: sorted(r["case_id"] for m in (rd("EXP-011b", "pair_release"), rd("EXP-012", s + "_added")) for r in m if r["split"] == s) for s in ("train", "val")}
    days = {r["pair_id"]: float(r["gap_days"]) for r in csv.DictReader(open(os.path.join(lists, "EXP-011a", "pairs", "pairs.csv")))}
    dev, t0 = torch.device("cuda" if torch.cuda.is_available() else "cpu"), time.time()

    def get(split):
        keep = ids[split][:: max(1, len(ids[split]) // a.limit)][: a.limit] if a.limit else ids[split]
        cs = J.load(src, set(keep))
        if len(cs) != len(keep) or {c.split for c in cs} != {split} or any(c.earlier is None for c in cs):
            raise SystemExit("STOP: %d of %d %s pairs found" % (len(cs), len(keep), split))
        for c in cs:
            c.days = days[c.id]
        return cs
    tr = get("train") if a.what != "alone" else []
    va = get("val") if a.what != "P" or a.no_earlier else []
    if {c.group for c in tr} & {c.group for c in va}:
        raise SystemExit("STOP: a patient is in training and validation")
    print("%s: %d training pairs, %d validation pairs, loaded in %.0f s, device %s" % (name, len(tr), len(va), time.time() - t0, dev), flush=True)
    if a.what == "P":
        g = groups(tr, 3)
        held = [c for c in tr if g[c.group] == a.part] if a.part else va
        use = [c for c in tr if g[c.group] != a.part]
        if {c.group for c in use} & {c.group for c in held}:
            raise SystemExit("STOP: a patient is in training and held out")
        train_predictor(use, held, a, out, dev)
    elif a.what == "judge":
        train_judge(tr, va, a, out, dev, root)
    else:
        alone(va, out, dev, root)
    open(os.path.join(out, "DONE"), "w").write("%d training pairs\n" % len(tr))
    print("DONE %s, %.0f min" % (name, (time.time() - t0) / 60))


if __name__ == "__main__":
    main()
