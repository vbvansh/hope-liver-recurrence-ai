#!/usr/bin/env python3
"""EXP-013 step 2: the judge, a small 3D network that compares each spot with references of the SAME patient.

Input per spot: two cubes of 32 x 32 x 32 voxels around it, 1 mm (32 mm wide: the spot itself) and 2 mm (64 mm wide: its
surroundings). References: the same cubes at healthy places of the patient's own liver (own), and on follow-up pairs
the same place in the aligned earlier scan (earlier). One shared encoder turns every cube pair into a vector; a small
attention network looks at the spot together with its references (any number, any may be missing); the last layer sees
the spot, spot minus own liver, and spot minus earlier scan. Output: A none / tumour / inside a large tumour; B none /
new / already there / inside a large tumour. "Inside a large tumour" = the spot's ball is too small to count as a hit
there (scorer: IoU >= 0.1); nnU-Net finds large tumours, the judge must not flood them with small marks.
Variants (--variant): full = with own-liver references; noown = the same network without them (B keeps the earlier scan,
needed to tell new from old). full - noown = what the own-liver comparison adds (the claim of the experiment).
Brightness is scaled the same way for every patient (HU / 100): the patient's own level is known through the references
only, otherwise noown would get it for free.
Training: per step 16 scans x 10 spots (tumour spots drawn tumour by tumour, the rest from the finder's spots, half of
them those the network currently finds most tumour-like); spots on haemangiomas (A), unsure outlines or closer than 4 mm
to an outline are left out. AdamW, cosine, mixed precision, moving average of the weights. No choice is made on the
validation data: fixed number of steps, last weights used.
A: --fold 1..5 = the patient groups of EXP-007b (trained on four, scores the fifth). B: training pairs -> validation pairs.
B with --fold 1..5 (EXP-014 part B): five groups of the TRAINING patients (seed 0), trained on four, scores the fifth; the
validation patients are not used at all. Give it its own --out: the folders are called B_<variant>_f<k>.
Partner marks (--partners <name>=<candidate folder> ...): the finished marks of an nnU-Net model on the held-out cases are
scored as well (at each mark's centre), so that join.py can combine both. --marks-only adds a partner to a finished run.
Output (--out/<data>_<variant>[_f<k>]/): model.pt, spots/<case>.npy (class probabilities at the finder's spots),
marks_<name>/<case>.npz (candidate ids and class probabilities), DONE.
Usage: python -I judge.py --data A --fold 1 --variant full --partners EXP-007b=<folder>   (envs/totalseg, one GPU)
"""
import argparse
import glob
import json
import math
import os
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
CLASSES = {"A": 3, "B": 4}               # the last one = inside a large tumour
R = 32                                   # half width (mm) of the wide cube; the narrow one is its central half
N_SCAN, N_SPOT, N_OWN, N_OWN_TEST = 16, 10, 8, 16


class Block(nn.Module):
    def __init__(self, a, b, stride):
        super().__init__()
        self.c1, self.n1 = nn.Conv3d(a, b, 3, stride, 1, bias=False), nn.GroupNorm(8, b)
        self.c2, self.n2 = nn.Conv3d(b, b, 3, 1, 1, bias=False), nn.GroupNorm(8, b)
        self.skip = nn.Conv3d(a, b, 1, stride, bias=False)

    def forward(self, x):
        return F.gelu(self.n2(self.c2(F.gelu(self.n1(self.c1(x))))) + self.skip(x))


class Judge(nn.Module):
    """forward(spot (S, 2, 32^3), own (C, M, 2, 32^3) or None, earlier (S, 2, 32^3) or None, scan index of each spot)"""

    def __init__(self, classes, dim=192):
        super().__init__()
        self.enc = nn.Sequential(nn.Conv3d(2, 32, 3, 1, 1, bias=False), nn.GroupNorm(8, 32), nn.GELU(),
                                 Block(32, 64, 2), Block(64, 96, 2), Block(96, 160, 2))
        self.proj = nn.Sequential(nn.Linear(320, dim), nn.LayerNorm(dim))
        self.kind = nn.Parameter(torch.randn(3, dim) * 0.02)       # spot, own liver, earlier scan
        layer = nn.TransformerEncoderLayer(dim, 6, 2 * dim, dropout=0.1, activation="gelu", batch_first=True, norm_first=True)
        self.att = nn.TransformerEncoder(layer, 2, enable_nested_tensor=False)
        self.head = nn.Sequential(nn.LayerNorm(3 * dim), nn.Dropout(0.2), nn.Linear(3 * dim, dim), nn.GELU(), nn.Linear(dim, classes))

    def vec(self, x):
        f = self.enc(x)                                            # (N, 160, 4, 4, 4): whole cube + its centre
        return self.proj(torch.cat([f.mean((2, 3, 4)), f[:, :, 1:3, 1:3, 1:3].mean((2, 3, 4))], 1))

    def forward(self, spot, own, earlier, scan):
        s = self.vec(spot)
        seq, d_own, d_old = [s + self.kind[0]], torch.zeros_like(s), torch.zeros_like(s)
        if own is not None:
            o = self.vec(own.flatten(0, 1)).view(own.shape[0], own.shape[1], -1)[scan]
            seq += list((o + self.kind[1]).unbind(1))
            d_own = s - o.mean(1)
        if earlier is not None:
            e = self.vec(earlier)
            seq.append(e + self.kind[2])
            d_old = s - e
        t = self.att(torch.stack(seq, 1))[:, 0]
        return self.head(torch.cat([t, d_own, d_old], 1))


def cut(vol, pts):
    """uint8 cubes (n, 64, 64, 64) around integer points; outside the stored area = 0 (-200 HU)."""
    out = np.zeros((len(pts), 2 * R, 2 * R, 2 * R), np.uint8)
    for k, p in enumerate(np.round(pts).astype(int)):
        a, b = p - R, p + R
        lo, hi = np.maximum(a, 0), np.minimum(b, vol.shape)
        if (hi > lo).all():
            out[k][tuple(slice(l - s, h - s) for l, h, s in zip(lo, hi, a))] = vol[tuple(slice(l, h) for l, h in zip(lo, hi))]
    return out


def two_scales(x):
    """uint8 (N, 64^3) on the GPU -> (N, 2, 32^3): centre at 1 mm, everything at 2 mm, HU / 100."""
    x = (x.float() * (400 / 255) - 200) / 100
    h = R // 2
    return torch.stack([x[:, h:-h, h:-h, h:-h], F.avg_pool3d(x[:, None], 2)[:, 0]], 1)


class Case:
    def __init__(self, path):
        z = np.load(path, allow_pickle=False)
        self.id = os.path.basename(path)[:-4]
        for k in ("scan", "spots", "ref", "spot_answer", "tumours", "offset"):
            setattr(self, k, z[k])
        self.earlier = z["earlier"] if "earlier" in z.files else None
        self.split, self.group = str(z["split"]), str(z["group"])
        self.neg = np.flatnonzero(self.spot_answer[:, 0] == 0) if len(self.spots) else np.zeros(0, int)
        self.hard = np.full(len(self.spots), 0.5, np.float32)      # how tumour-like the network found each spot last time


def draw(c, data, rng):
    """Points and classes of one scan for one step (tumour centres are moved by up to 2 mm)."""
    use = c.tumours[(c.tumours[:, 4] == 1) | ((data == "B") & (c.tumours[:, 4] == 2))]
    pts, cls, idx = [], [], []
    if len(use):
        for t in use[rng.permutation(len(use))[: N_SPOT // 2 - 1]]:
            own = np.flatnonzero((c.spot_answer[:, 1] == t[3]) & (c.spot_answer[:, 0] != 3)) if len(c.spots) else []
            large = CLASSES[data] - 1
            if len(own) and rng.random() < 0.7:
                i = rng.choice(own)
                p, k = c.spots[i, :3], int(c.spot_answer[i, 0])
            else:                                                  # the tumour's centre; more than 20 mm wide = large
                p, k = t[:3], 4 if t[5] > 4200 else int(t[4])
            pts.append(p); cls.append(large if k == 4 else k); idx.append(-1)
    n = min(N_SPOT - len(pts), len(c.neg))
    if n:
        h = c.hard[c.neg] + 0.02
        a = rng.choice(c.neg, min(n // 2, int((h > 0).sum())), replace=False, p=h / h.sum())
        b = rng.choice(c.neg, n - len(a), replace=False)
        for i in [*a, *b]:
            pts.append(c.spots[i, :3]); cls.append(0); idx.append(int(i))
    return np.array(pts, np.float32).reshape(-1, 3), cls, idx


def augment(spot, own, old, scan, g):
    """Same turn / flip for all cubes of a scan; same brightness change for spot and own liver, another for the earlier scan."""
    n = int(own.shape[0]) if own is not None else int(scan.max()) + 1
    flips, turn = torch.randint(0, 2, (n, 3), generator=g), torch.randint(0, 4, (n,), generator=g)
    gain, shift = 1 + 0.08 * torch.randn(n, 2, generator=g), 0.08 * torch.randn(n, 2, generator=g)
    noise = 0.06 * torch.rand(n, generator=g)

    def do(x, k, which):
        d = [i + 2 for i in range(3) if flips[k, i]]
        x = torch.flip(x, d) if d else x
        x = torch.rot90(x, int(turn[k]), (3, 4))
        x = x * gain[k, which].item() + shift[k, which].item()
        return x + noise[k].item() * torch.randn_like(x)

    out = [torch.empty_like(spot), None if own is None else torch.empty_like(own), None if old is None else torch.empty_like(old)]
    for k in range(n):
        m = scan == k
        if m.any():
            out[0][m] = do(spot[m], k, 0)
            if old is not None:
                out[2][m] = do(old[m], k, 1)
        if own is not None:
            out[1][k] = do(own[k], k, 0)
    return out


def load(folder, keep, workers=8):
    from concurrent.futures import ThreadPoolExecutor
    files = [f for f in sorted(glob.glob(os.path.join(folder, "*.npz"))) if ".part" not in f and os.path.basename(f)[:-4] in keep]
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(Case, files))


def batch(cases, data, own, rng, dev):
    pts = [draw(c, data, rng) for c in cases]
    S, O, E, scan, cls = [], [], [], [], []
    for k, (c, (p, y, _)) in enumerate(zip(cases, pts)):
        q = p + rng.integers(-2, 3, p.shape)
        S.append(cut(c.scan, q))
        if own:
            O.append(cut(c.scan, c.ref[rng.choice(len(c.ref), N_OWN, replace=len(c.ref) < N_OWN)]))
        if c.earlier is not None:
            E.append(cut(c.earlier, q + rng.integers(-1, 2, q.shape)))
        scan += [k] * len(y)
        cls += y
    up = lambda a: two_scales(torch.from_numpy(np.concatenate(a)).to(dev, non_blocking=True))  # noqa: E731
    o = up(O).view(len(cases), N_OWN, 2, R, R, R) if own else None
    return up(S), o, up(E) if E else None, torch.tensor(scan, device=dev), torch.tensor(cls, device=dev), pts


@torch.no_grad()
def predict(net, c, pts, own, dev, classes, chunk=150):
    """Class probabilities at the given points of one scan, mean over 4 flips (always the same reference places)."""
    if not len(pts):
        return np.zeros((0, classes), np.float32)
    o = None
    if own:
        o = two_scales(torch.from_numpy(cut(c.scan, c.ref[:N_OWN_TEST])).to(dev))[None]
    out = []
    for i in range(0, len(pts), chunk):
        s = two_scales(torch.from_numpy(cut(c.scan, pts[i:i + chunk])).to(dev))
        e = two_scales(torch.from_numpy(cut(c.earlier, pts[i:i + chunk])).to(dev)) if c.earlier is not None else None
        z = torch.zeros(len(s), dtype=torch.long, device=dev)
        p = 0
        for d in ([], [4], [3], [3, 4]):
            f = (lambda x: x) if not d else (lambda x: torch.flip(x, d))
            with torch.autocast(dev.type, enabled=dev.type == "cuda"):
                y = net(f(s), None if o is None else torch.flip(o, [k + 1 for k in d]) if d else o, None if e is None else f(e), z)
            p = p + y.float().softmax(1) / 4
        out.append(p.cpu().numpy())
    return np.concatenate(out)


def score(net, cases, out, own, k, dev, partners, spots):
    net.eval()
    for q in partners:
        os.makedirs(os.path.join(out, "marks_" + q.split("=")[0]), exist_ok=True)
    left = 0
    for c in cases:
        use = own and len(c.ref) > 0
        if spots:
            np.save(os.path.join(out, "spots", c.id + ".npy"), predict(net, c, c.spots[:, :3], use, dev, k))
        for q in partners:
            name, folder = q.split("=", 1)
            if not os.path.exists(os.path.join(folder, c.id + "_candidates.nii.gz")) and c.id not in partner_cases(folder):
                left += 1                                        # e.g. pairs this partner was never run on
                continue
            num, pts = marks_of(folder, c.id, c.offset)
            np.savez(os.path.join(out, "marks_" + name, c.id + ".npz"), ids=num, prob=predict(net, c, pts, use, dev, k))
    if left:
        print("note: %d cases without marks of a partner" % left)


def partner_cases(folder):
    """Cases the partner has scores for (a case with scores but no map is an error, not a gap)."""
    if folder not in _LISTS:
        import csv
        f = os.path.join(folder, "patient_scores.csv")
        if not os.path.exists(f):
            raise SystemExit("STOP: partner folder without patient_scores.csv")
        _LISTS[folder] = {r["case_id"] for r in csv.DictReader(open(f))}
    return _LISTS[folder]


_LISTS = {}


def marks_of(folder, case, offset):
    """An nnU-Net model's marks of one case: candidate ids and the voxel of each mark that is nearest to its centre."""
    import SimpleITK as sitk
    from scipy import ndimage as nd
    f = os.path.join(folder, case + "_candidates.nii.gz")
    if not os.path.exists(f):
        raise SystemExit("STOP: a held-out case has no marks in the partner's folder")
    m = sitk.GetArrayFromImage(sitk.ReadImage(f))
    num, pts = [], []
    for k, b in enumerate(nd.find_objects(m), 1):
        if b is not None:
            p = np.argwhere(m[b] == k)
            pts.append(p[((p - p.mean(0)) ** 2).sum(1).argmin()] + [s.start for s in b] - offset)
            num.append(k)
    return np.array(num, np.int32), np.array(pts, np.float32).reshape(-1, 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", required=True, choices=["A", "B"])
    ap.add_argument("--variant", required=True, choices=["full", "noown"])
    ap.add_argument("--fold", type=int, default=0, help="patient group 1-5 that is held out (A: always; B: only EXP-014)")
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--spots", default=None, help="folder made by make_spots.py (default <project>/work/exp013)")
    ap.add_argument("--out", default=None, help="default <project>/checkpoints/EXP-013")
    ap.add_argument("--partners", nargs="*", default=[], help="<name>=<folder with candidate maps of the held-out cases>")
    ap.add_argument("--marks-only", action="store_true", help="only score partner marks with a finished model")
    ap.add_argument("--steps", type=int, default=12000)
    ap.add_argument("--limit", type=int, default=0, help="only N training and N held-out cases (tests)")
    a = ap.parse_args()
    src = os.path.join(a.spots or os.path.join(a.project, "work", "exp013"), a.data)
    name = "%s_%s" % (a.data, a.variant) + ("_f%d" % a.fold if a.data == "A" or a.fold else "")
    out = os.path.join(a.out or os.path.join(a.project, "checkpoints", "EXP-013"), name)
    if os.path.exists(os.path.join(out, "DONE")) != a.marks_only:
        print("already done" if not a.marks_only else "STOP: the model is not trained yet"); raise SystemExit(int(a.marks_only))
    os.makedirs(os.path.join(out, "spots"), exist_ok=True)
    have = {os.path.basename(f)[:-4] for f in glob.glob(os.path.join(src, "*.npz")) if ".part" not in f}
    if a.data == "A":
        f = os.path.join(a.project, "processed", "nnunet", "nnUNet_preprocessed", "Dataset502_HOPELiverV11PVP", "splits_final.json")
        s = json.load(open(f))[a.fold]
        if a.fold not in (1, 2, 3, 4, 5):
            raise SystemExit("STOP: --fold must be 1-5 for data A")
        train, held = set(s["train"]), set(s["val"])
    else:
        f = os.path.join(src, "expected.txt")
        want = {l.strip() for l in open(f) if l.strip()} if os.path.exists(f) else set()
        if not a.limit and (not want or want - have):
            raise SystemExit("STOP: %d cases have no spot file (make_spots.py)" % len(want - have))
        sp = {c: str(np.load(os.path.join(src, c + ".npz"))["split"]) for c in have}
        train, held = {c for c in sp if sp[c] == "train"}, {c for c in sp if sp[c] == "val"}
        if a.fold:
            if a.fold not in (1, 2, 3, 4, 5) or not a.out:
                raise SystemExit("STOP: --fold must be 1-5 and needs its own --out for data B")
            pat = {c: str(np.load(os.path.join(src, c + ".npz"))["group"]) for c in train}
            names = sorted(set(pat.values()))
            part = dict(zip(names, np.random.default_rng(0).permutation(len(names)) % 5 + 1))
            held = {c for c in train if part[pat[c]] == a.fold}
            train = train - held
    if train & held:
        raise SystemExit("STOP: training and held-out cases overlap")
    if not a.limit and (train | held) - have:
        raise SystemExit("STOP: %d cases have no spot file (make_spots.py)" % len((train | held) - have))
    if a.limit:
        train, held = set(sorted(train & have)[: a.limit]), set(sorted(held & have)[: a.limit])
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    own, k = a.variant == "full", CLASSES[a.data]
    t0 = time.time()
    if a.marks_only:
        ema = Judge(k).to(dev)
        ema.load_state_dict(torch.load(os.path.join(out, "model.pt"), map_location=dev, weights_only=True)["model"])
        return score(ema, load(src, held), out, own, k, dev, a.partners, False)
    torch.manual_seed(a.fold); g = torch.Generator().manual_seed(a.fold)
    tr = load(src, train)
    tr = [c for c in tr if len(c.ref) and (len(c.neg) or len(c.tumours))]
    groups = {c.group for c in tr}
    print("%s: %d training cases, %d held out, loaded in %.0f s, device %s" % (name, len(tr), len(held), time.time() - t0, dev), flush=True)
    net = Judge(k).to(dev)
    ema = Judge(k).to(dev); ema.load_state_dict(net.state_dict())
    opt = torch.optim.AdamW(net.parameters(), 3e-4, weight_decay=0.05)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda i: min(1, (i + 1) / 500) * 0.5 * (1 + math.cos(math.pi * min(1, i / a.steps))))
    scaler = torch.amp.GradScaler(enabled=dev.type == "cuda")
    with_t = [i for i, c in enumerate(tr) if (c.tumours[:, 4] == 1).any()]
    from concurrent.futures import ThreadPoolExecutor
    pool, seeds = ThreadPoolExecutor(6), np.random.SeedSequence(a.fold)

    def make(seq):
        r = np.random.default_rng(seq)
        half = r.choice(with_t, N_SCAN // 2, replace=len(with_t) < N_SCAN // 2)      # half of the scans have a target tumour
        pick = [tr[i] for i in [*half, *r.choice(len(tr), N_SCAN - len(half), replace=len(tr) < N_SCAN)]]
        return pick, batch(pick, a.data, own, r, dev)

    queue = [pool.submit(make, s) for s in seeds.spawn(8)]
    loss_sum, t1 = 0.0, time.time()
    for step in range(1, a.steps + 1):
        pick, (s, o, e, scan, y, pts) = queue.pop(0).result()
        queue.append(pool.submit(make, seeds.spawn(1)[0]))
        net.train()
        s, o, e = augment(s, o, e, scan, g)
        with torch.autocast(dev.type, enabled=dev.type == "cuda"):
            z = net(s, o, e, scan)
            loss = F.cross_entropy(z.float(), y)
        opt.zero_grad(set_to_none=True)
        scaler.scale(loss).backward()
        scaler.unscale_(opt); nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        scaler.step(opt); scaler.update(); sched.step()
        w = min(0.999, step / (step + 10))
        with torch.no_grad():
            for q, p in zip(ema.parameters(), net.parameters()):
                q.lerp_(p, 1 - w)
        prob = (1 - z.detach().float().softmax(1)[:, 0]).cpu().numpy()
        j = 0
        for c, (_, cl, idx) in zip(pick, pts):
            for i in idx:
                if i >= 0:
                    c.hard[i] = prob[j]
                j += 1
        loss_sum += loss.item()
        if step % max(1, a.steps // 24) == 0:
            n = max(1, a.steps // 24)
            print("  step %d / %d, loss %.3f, %.2f s per step" % (step, a.steps, loss_sum / n, (time.time() - t1) / n), flush=True)
            loss_sum, t1 = 0.0, time.time()
    pool.shutdown(wait=True, cancel_futures=True)
    torch.save({"model": ema.state_dict(), "classes": k, "variant": a.variant, "data": a.data, "fold": a.fold, "steps": a.steps}, os.path.join(out, "model.pt"))
    del tr
    ema.eval()
    va = load(src, held)
    if groups & {c.group for c in va}:
        raise SystemExit("STOP: a patient is in training and held out")
    score(ema, va, out, own, k, dev, a.partners, True)
    open(os.path.join(out, "DONE"), "w").write("%d held-out cases\n" % len(va))
    print("scored %d held-out cases; total %.0f min" % (len(va), (time.time() - t0) / 60))


if __name__ == "__main__":
    main()
