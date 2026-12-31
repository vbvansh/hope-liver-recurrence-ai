#!/usr/bin/env python3
"""EXP-016, step 3: data, practice, training and prediction of the new model (network.py).

  cache     every used pair -> one compressed file (blosc2, uint8): new scan, last scan aligned onto it, memory map (0 / 1 still
            visible / 2 gone), labels (1 new, 2 already there, 3 unsure), liver; and the list of its tumours (centre, radius). CPU,
            array tasks.
  practice  the encoder rebuilds hidden 8 mm cubes (60 % of a 96 mm crop) of single scans, no labels; TRAINING patients only, every
            contrast phase.
  train     crops of 96 mm: 55 % around a new tumour, 15 % around an old one, 15 % at a place where cancer is gone, 15 % anywhere in
            the liver. Losses: centre points (focal; every tumour counts the same, whatever its size), radius, rough outline. Unsure
            tumours and tumours whose centre lies outside the crop are left out. The last scan and the map are moved by up to 3 mm
            against the new scan (alignment is never perfect); crops are flipped, turned (up to 15 degrees), made smaller or larger
            (0.85 to 1.15), brighter or darker, and noise is added, all against learning by heart. AdamW, weight decay 0.03. --start: encoder from the practice. Ablations: --no-map, --no-gone, --no-last,
            --no-look (see their help).
            Every 1,000 steps the loss on fixed crops of validation AND of training patients is logged (log.csv): the gap between
            the two shows overfitting. Last weights (moving average) are used; nothing is chosen on validation here.
  predict   whole scans in overlapping windows; peaks of the "new tumour" map = marks with a score; each mark gets the rough outline
            around it, or a ball of the predicted radius. Output for evaluate.sh: <case>_candidates.nii.gz, scores.csv,
            patient_scores.csv (highest score of the pair = "is it back?").
All steps can be repeated: finished files are skipped, training goes on from its last checkpoint.
Usage: python -I new_model.py cache --project <HOPE_ROOT> --task K --tasks N
       python -I new_model.py practice --project <HOPE_ROOT> --out <folder> [--steps 40000]
       python -I new_model.py train --project <HOPE_ROOT> --out <folder> [--start <practice folder>] [--no-map] [--seed 0] [--steps 60000]
       python -I new_model.py predict --project <HOPE_ROOT> --out <folder> --split val --to <candidate folder>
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
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from network import Model, Practice  # noqa: E402
SIDE, CELL = 96, 2                                                  # crop (mm = voxels), output cell


def scale(x):
    """uint8 (0..255 = -200..200 HU) -> about -2..2"""
    return (x.float() * (400 / 255) - 200) / 100


# ---------------------------------------------------------------- cache
def cache(a):
    import blosc2
    import pandas as pd
    import SimpleITK as sitk
    R2, folder = os.path.join(a.project, "outputs", "experiments", "round2"), a.cache
    aligned = os.path.join(a.project, "outputs", "experiments", "EXP-011a", "aligned")
    os.makedirs(folder, exist_ok=True)
    pairs = pd.read_csv(os.path.join(R2, "pairs", "pairs.csv"), low_memory=False, dtype={"pair_id": str}).set_index("pair_id")
    used = sorted(pd.read_csv(a.group, dtype=str).pair_id)
    used = [p for p in used if p in set(a.only)] if a.only else used[a.task - 1::a.tasks]
    arr = lambda f: sitk.GetArrayFromImage(sitk.ReadImage(f))  # noqa: E731
    hu = lambda x: np.round((np.clip(x.astype(np.float32), -200, 200) + 200) * (255 / 400)).astype(np.uint8)  # noqa: E731
    n = 0
    for p in used:
        file = os.path.join(folder, p + ".b2nd")
        if os.path.exists(file) and os.path.exists(file[:-5] + ".npy"):
            continue
        r = pairs.loc[p]
        case = os.path.join(a.project, "processed", "cancerverse_%s" % r.version, "cases", r.current_scan)
        lab = arr(os.path.join(a.cases, p, "lesion_label.nii.gz"))
        ids = arr(os.path.join(a.cases, p, "lesion_instances.nii.gz"))
        x = np.stack([hu(arr(os.path.join(case, "image.nii.gz"))), hu(arr(os.path.join(aligned, p, "prior_on_current.nii.gz"))),
                      arr(os.path.join(a.memory, p + ".nii.gz")), lab.astype(np.uint8), (arr(os.path.join(case, "liver.nii.gz")) > 0).astype(np.uint8)])
        rows = []
        for i in np.unique(ids[ids > 0]):
            z = np.argwhere(ids == i)
            c = z[((z - z.mean(0)) ** 2).sum(1).argmin()]              # the tumour's voxel nearest to its centre
            rows.append((*c, (3 * len(z) / (4 * math.pi)) ** (1 / 3), int(lab[tuple(c)])))
        part = os.path.join(folder, ".%s.part%d.b2nd" % (p, os.getpid()))
        if os.path.exists(part):
            os.remove(part)
        blosc2.asarray(np.ascontiguousarray(x), urlpath=part, chunks=(1, 64, 64, 64), blocks=(1, 32, 32, 32),
                       cparams={"codec": blosc2.Codec.ZSTD, "clevel": 3, "nthreads": 2})
        np.save(file[:-5] + ".npy", np.array(rows, np.float32).reshape(-1, 5))
        os.replace(part, file)
        n += 1
    print("done: %d pairs in this task, %d made now" % (len(used), n))


# ---------------------------------------------------------------- crops
def window(vol, corner, channels):
    """(len(channels), SIDE^3) from an open array (c, z, y, x); outside the scan = 0"""
    out = np.zeros((len(channels),) + (SIDE,) * 3, np.uint8)
    lo, hi = np.maximum(corner, 0), np.minimum(np.array(corner) + SIDE, vol.shape[1:])
    if (hi > lo).all():
        t = tuple(slice(int(l - c), int(h - c)) for l, h, c in zip(lo, hi, corner))
        for k, c in enumerate(channels):
            out[(k,) + t] = vol[(c,) + tuple(slice(int(l), int(h)) for l, h in zip(lo, hi))]
    return out


class Pairs(torch.utils.data.IterableDataset):
    """Random crops of the pairs of one split; with fixed=N the same N crops every time."""

    def __init__(self, folder, ids, seed, fixed=0):
        self.folder, self.ids, self.seed, self.fixed = folder, list(ids), seed, fixed
        self.table = {p: np.load(os.path.join(folder, p + ".npy")) for p in self.ids}
        self.by = {k: [p for p in self.ids if (self.table[p][:, 4] == k).any()] for k in (1, 2)}
        self.open = {}

    def vol(self, p):
        import blosc2
        blosc2.set_nthreads(1)
        if p not in self.open:
            if len(self.open) > 64:
                self.open.pop(next(iter(self.open)))
            self.open[p] = blosc2.open(os.path.join(self.folder, p + ".b2nd"), mode="r")
        return self.open[p]

    def one(self, rng, change):
        u = rng.random()
        kind = "new" if u < 0.55 else "old" if u < 0.70 else "gone" if u < 0.85 else "liver"
        if kind in ("new", "old") and self.by[1 if kind == "new" else 2]:
            k = 1 if kind == "new" else 2
            weight = [min((self.table[p][:, 4] == k).sum(), 6) for p in self.by[k]]   # a pair with 40 tumours must not rule
            p = self.by[k][rng.choice(len(weight), p=np.array(weight) / sum(weight))]
            t = self.table[p]
            c = t[rng.choice(np.flatnonzero(t[:, 4] == k)), :3]
            v = self.vol(p)
        else:
            for _ in range(20):
                p = self.ids[rng.integers(len(self.ids))]
                v = self.vol(p)
                ch, want = (2, 2) if kind == "gone" else (4, 1)
                z = np.argwhere(v[ch][::3, ::3, ::3] == want) * 3
                if len(z):
                    break
            else:
                z = np.array([np.array(v.shape[1:]) // 2])
            c = z[rng.integers(len(z))]
        corner = np.round(c - SIDE / 2 + rng.uniform(-SIDE / 3, SIDE / 3, 3)).astype(int)
        x = window(v, corner, (0, 1, 2, 3))
        if change:                                                  # last scan and map moved against the new scan
            s = rng.integers(-3, 4, 3)
            x[1:3] = np.roll(x[1:3], tuple(s), (1, 2, 3))
        centre = np.zeros((SIDE,) * 3, np.float32)                  # radius at the centre voxel, negative = already there
        for z, y, w, r, k in self.table[p]:
            q = np.array([z, y, w], int) - corner
            if ((q >= 0) & (q < SIDE)).all() and k in (1, 2):
                centre[tuple(q)] = r if k == 1 else -r
        x = np.concatenate([x.astype(np.float32), centre[None]])
        if change:
            for ax in (1, 2, 3):
                if rng.random() < 0.5:
                    x = np.flip(x, ax)
            x = np.rot90(x, rng.integers(4), (2, 3))
        return torch.from_numpy(x.copy())

    def __iter__(self):
        w = torch.utils.data.get_worker_info()
        i, n = (w.id, w.num_workers) if w else (0, 1)
        if self.fixed:
            for k in range(i, self.fixed, n):
                yield self.one(np.random.default_rng([self.seed, k]), False)
            return
        rng = np.random.default_rng([self.seed, i, int(time.time())])
        while True:
            yield self.one(rng, True)


def targets(x):
    """Batch of crops (B, 5, SIDE^3) -> maps at 2 mm: heat (B, 2), radius, where a radius is known, outline class, weight."""
    lab, cen = x[:, 3], x[:, 4]
    n = SIDE // CELL
    dev = x.device
    heat, rad = torch.zeros(len(x), 2, n, n, n, device=dev), torch.zeros(len(x), n, n, n, device=dev)
    ax = torch.arange(n, device=dev).float()
    seg = F.max_pool3d((lab == 1).float()[:, None], CELL)[:, 0]
    old = F.max_pool3d((lab == 2).float()[:, None], CELL)[:, 0]
    outline = torch.where(seg > 0, 1, torch.where(old > 0, 2, 0))
    ignore = F.max_pool3d((lab == 3).float()[:, None], CELL)[:, 0] > 0
    reach = torch.zeros_like(seg, dtype=torch.bool)                  # cells that belong to a tumour whose centre is in the crop
    for b, z, y, w in (cen != 0).nonzero().tolist():
        r = cen[b, z, y, w].item()
        k, r = (0, r) if r > 0 else (1, -r)
        q, s = (z // CELL, y // CELL, w // CELL), max(r / CELL / 2.5, 0.8)
        d2 = (ax - q[0])[:, None, None] ** 2 + (ax - q[1])[None, :, None] ** 2 + (ax - q[2])[None, None] ** 2
        heat[b, k] = torch.maximum(heat[b, k], torch.exp(-d2 / (2 * s * s)))
        heat[(b, k) + q], rad[(b,) + q] = 1.0, math.log(max(r, 1.0))
        reach[b] |= d2.sqrt() * CELL <= 2 * r + 4
    weight = (~ignore & ((outline == 0) | reach)).float()
    return heat, rad, (heat == 1).any(1), outline, ignore, weight


def losses(points, outline, x):
    heat, rad, known, cls, ignore, weight = targets(x)
    p = points[:, :2].float()
    logp, logq = F.logsigmoid(p), F.logsigmoid(-p)
    pr = p.sigmoid()
    pos = heat == 1
    each = torch.where(pos, -(1 - pr) ** 2 * logp, -(1 - heat) ** 4 * pr ** 2 * logq) * torch.where(pos, 1.0, weight[:, None])
    count = pos.sum().clamp(min=1)
    point = each.sum() / count
    size = (points[:, 2].float() - rad).abs()[known].sum() / count
    seg = outline.float()
    ce = F.cross_entropy(seg, cls.masked_fill(ignore, 0), reduction="none", weight=torch.tensor([1.0, 3.0, 3.0], device=x.device))
    ce = (ce * ~ignore).sum() / (~ignore).sum()
    s = seg.softmax(1) * ~ignore[:, None]
    one = F.one_hot(cls.masked_fill(ignore, 0), 3).permute(0, 4, 1, 2, 3) * ~ignore[:, None]
    dice = 1 - ((2 * (s * one).sum((0, 2, 3, 4)) + 1) / ((s + one).sum((0, 2, 3, 4)) + 1))[1:].mean()
    return point, size, ce + dice


def turn(x, angle=15.0, size=0.15, part=0.7):
    """Small random rotations (up to 15 degrees around every axis) and size changes (0.85 to 1.15) of whole crops, for 70 % of them:
    scans linear, map and labels nearest voxel; the centres are moved by the same rule and the radii change with the size."""
    n, dev = x.shape[-1], x.device
    a = (2 * torch.rand(len(x), 3, device=dev) - 1) * math.radians(angle)
    s = 1 + (2 * torch.rand(len(x), device=dev) - 1) * size
    keep = torch.rand(len(x), device=dev) >= part
    a[keep], s[keep] = 0.0, 1.0
    c, d, o, i = a.cos(), a.sin(), torch.zeros(len(x), device=dev), torch.ones(len(x), device=dev)
    rx = torch.stack([i, o, o, o, c[:, 0], -d[:, 0], o, d[:, 0], c[:, 0]], 1).view(-1, 3, 3)
    ry = torch.stack([c[:, 1], o, d[:, 1], o, i, o, -d[:, 1], o, c[:, 1]], 1).view(-1, 3, 3)
    rz = torch.stack([c[:, 2], -d[:, 2], o, d[:, 2], c[:, 2], o, o, o, i], 1).view(-1, 3, 3)
    m = rz @ ry @ rx                                                # new place (x, y, z) -> old place = m * new / s
    grid = F.affine_grid(torch.cat([m / s[:, None, None], torch.zeros(len(x), 3, 1, device=dev)], 2), (len(x), 1, n, n, n), align_corners=False)
    out = torch.zeros_like(x)
    out[:, :2] = F.grid_sample(x[:, :2], grid, mode="bilinear", padding_mode="zeros", align_corners=False)
    out[:, 2:4] = F.grid_sample(x[:, 2:4], grid, mode="nearest", padding_mode="zeros", align_corners=False)
    w = (x[:, 4] != 0).nonzero()
    if len(w):
        old = (2 * w[:, [3, 2, 1]].float() + 1) / n - 1               # (x, y, z) in -1..1
        new = torch.einsum("kji,kj->ki", m[w[:, 0]], old) * s[w[:, 0], None]
        q = (((new + 1) * n - 1) / 2).round().long()[:, [2, 1, 0]]
        ok = ((q >= 0) & (q < n)).all(1)
        b, q, v = w[ok, 0], q[ok], x[w[:, 0], 4, w[:, 1], w[:, 2], w[:, 3]][ok] * s[w[ok, 0]]
        out[b, 4, q[:, 0], q[:, 1], q[:, 2]] = v
    return out


def feed(x, off):
    """off: what is switched off for an ablation (set of "map", "gone", "last"); True / False = without / with the whole map"""
    off = off if isinstance(off, (set, frozenset)) else {"map"} if off else set()
    m = x[:, 2:3]
    memory = torch.cat([m == 1, m == 2], 1).float()
    if "gone" in off:                                                # only the outlines of the last scan, no older places
        memory = memory * torch.tensor([1.0, 0.0], device=x.device).view(1, 2, 1, 1, 1)
    last = scale(x[:, 1:2])
    return scale(x[:, :1]), torch.zeros_like(last) if "last" in off else last, torch.zeros_like(memory) if "map" in off else memory


def switched_off(a):
    return {k for k in ("map", "gone", "last") if getattr(a, "no_" + k, False)}


def new_net(a):
    """The network of this run; a finished run is always rebuilt from its own settings.json."""
    f = os.path.join(a.out, "settings.json")
    if a.what == "predict" and os.path.exists(f):
        with open(f) as h:
            s = json.load(h)
        for k in ("no_map", "no_gone", "no_last", "no_look"):
            setattr(a, k, s.get(k, "False") == "True")
    return Model(look=not getattr(a, "no_look", False))


# ---------------------------------------------------------------- training
class Average:
    def __init__(self, net, keep=0.999):
        self.keep, self.w = keep, {k: v.detach().clone() for k, v in net.state_dict().items()}

    def update(self, net):
        for k, v in net.state_dict().items():
            if v.dtype.is_floating_point:
                self.w[k].lerp_(v.detach(), 1 - self.keep)
            else:
                self.w[k].copy_(v)


def splits(a):
    with open(a.group, newline="") as f:
        rows = list(csv.DictReader(f))
    return {s: sorted(r["pair_id"] for r in rows if r["split"] == s) for s in ("train", "val", "test")}


def loop(a, net, stream, step_loss, check, dev):
    """Shared training loop: AdamW, warm-up + cosine, mixed precision, moving average, checkpoint every 1,000 steps."""
    os.makedirs(a.out, exist_ok=True)
    net.to(dev)
    opt = torch.optim.AdamW(net.parameters(), lr=a.lr, weight_decay=0.03)
    amp = torch.amp.GradScaler(enabled=dev.type == "cuda")
    avg, start, last = Average(net), 0, os.path.join(a.out, "last.pt")
    if os.path.exists(last):
        s = torch.load(last, map_location=dev, weights_only=True)
        net.load_state_dict(s["net"]), opt.load_state_dict(s["opt"]), amp.load_state_dict(s["amp"])
        avg.w, start = {k: v.to(dev) for k, v in s["avg"].items()}, s["step"]
        print("continuing from step %d" % start, flush=True)
    log, t0, run = os.path.join(a.out, "log.csv"), time.time(), []
    if not os.path.exists(log):
        with open(log, "w") as f:
            f.write("step,running,check_train,check_val,minutes\n")
    it = iter(stream)
    for step in range(start + 1, a.steps + 1):
        for g in opt.param_groups:
            g["lr"] = a.lr * min(step / 500, 1) * (0.5 + 0.5 * math.cos(math.pi * step / a.steps)) + 1e-6
        x = next(it).to(dev, non_blocking=True)
        with torch.autocast(dev.type, enabled=dev.type == "cuda"):
            loss = step_loss(net, x)
        if not torch.isfinite(loss):
            raise SystemExit("STOP: the loss is not a number at step %d" % step)
        opt.zero_grad(set_to_none=True)
        amp.scale(loss).backward()
        amp.unscale_(opt)
        torch.nn.utils.clip_grad_norm_(net.parameters(), 5.0)
        amp.step(opt), amp.update()
        avg.update(net)
        run.append(loss.item())
        if step % a.every == 0 or step == a.steps:
            tr, va = check(net, avg)
            with open(log, "a") as f:
                f.write("%d,%.4f,%.4f,%.4f,%.1f\n" % (step, np.mean(run), tr, va, (time.time() - t0) / 60))
            print("step %d: running %.4f | known patients %.4f, unseen patients %.4f | %.1f min" % (step, np.mean(run), tr, va, (time.time() - t0) / 60), flush=True)
            run = []
            torch.save({"net": net.state_dict(), "avg": avg.w, "opt": opt.state_dict(), "amp": amp.state_dict(), "step": step}, last + ".part")
            os.replace(last + ".part", last)
    torch.save(avg.w, os.path.join(a.out, "model.pt"))
    open(os.path.join(a.out, "DONE"), "w").close()
    print("DONE, %d steps" % a.steps)


def loader(data, batch, workers):
    return torch.utils.data.DataLoader(data, batch_size=batch, num_workers=workers, pin_memory=torch.cuda.is_available(), drop_last=not data.fixed,
                                       persistent_workers=workers > 0 and not data.fixed)


def train(a, dev):
    if os.path.exists(os.path.join(a.out, "DONE")):
        return print("already trained")
    torch.manual_seed(a.seed)
    S = splits(a)
    if a.limit:
        S = {k: v[: a.limit] for k, v in S.items()}
    net, off = new_net(a), switched_off(a)
    if a.start:
        w = torch.load(os.path.join(a.start, "model.pt"), map_location="cpu", weights_only=True)
        net.encoder.load_state_dict({k[len("encoder."):]: v for k, v in w.items() if k.startswith("encoder.")})
        print("encoder from the practice")
    print("%.1f million weights; pairs: training %d, validation %d; switched off: %s; seed %d" % (
        sum(p.numel() for p in net.parameters()) / 1e6, len(S["train"]), len(S["val"]), ", ".join(sorted(off | ({"look"} if a.no_look else set()))) or "nothing", a.seed), flush=True)
    json.dump({k: str(v) for k, v in vars(a).items()}, open(os.path.join(os.makedirs(a.out, exist_ok=True) or a.out, "settings.json"), "w"), indent=1)

    def step_loss(m, x):
        with torch.autocast(dev.type, enabled=False):
            x = turn(x.float())
        g = 1 + 0.1 * torch.randn(len(x), 2, 1, 1, 1, device=x.device)
        n, l, mem = feed(x, off)
        n = n * g[:, :1] + 0.1 * torch.randn(len(x), 1, 1, 1, 1, device=x.device) + 0.08 * torch.rand(1, device=x.device) * torch.randn_like(n)
        l = l * g[:, 1:] + 0.1 * torch.randn(len(x), 1, 1, 1, 1, device=x.device) + 0.08 * torch.rand(1, device=x.device) * torch.randn_like(l)
        p, r, s = losses(*m(n, l, mem), x)
        return p + 0.5 * r + 0.5 * s

    fixed = [Pairs(a.cache, S[k], 7, a.check) for k in ("train", "val")]
    probe = new_net(a).to(dev).eval()

    @torch.no_grad()
    def check(m, avg):
        probe.load_state_dict(avg.w)
        out = []
        for d in fixed:
            v = []
            for x in loader(d, a.batch, min(a.workers, 4)):
                x = x.to(dev).float()
                with torch.autocast(dev.type, enabled=dev.type == "cuda"):
                    y = probe(*feed(x, off))
                v.append(losses(*y, x)[0].item())
            out.append(float(np.mean(v)))
        return out

    loop(a, net, loader(Pairs(a.cache, S["train"], a.seed), a.batch, a.workers), step_loss, check, dev)


class Scans(torch.utils.data.IterableDataset):
    """Practice: crops of single scans (no labels); 8 crops from every scan that is read."""
    fixed = 0

    def __init__(self, files, seed):
        self.files, self.seed = files, seed

    def __iter__(self):
        import SimpleITK as sitk
        sitk.ProcessObject.SetGlobalDefaultNumberOfThreads(1)
        w = torch.utils.data.get_worker_info()
        rng = np.random.default_rng([self.seed, w.id if w else 0, int(time.time())])
        store = []
        while True:
            while len(store) < 32:
                f = self.files[rng.integers(len(self.files))]
                x = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(f, "image.nii.gz"))).astype(np.float32)
                x = np.round((np.clip(x, -200, 200) + 200) * (255 / 400)).astype(np.uint8)[None]
                z = np.argwhere(sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(f, "liver.nii.gz")))[::4, ::4, ::4] > 0) * 4
                for c in z[rng.integers(len(z), size=8)] if len(z) else []:
                    y = window(x, np.round(c - SIDE / 2 + rng.uniform(-24, 24, 3)).astype(int), (0,))
                    for ax in (1, 2, 3):
                        if rng.random() < 0.5:
                            y = np.flip(y, ax)
                    store.append(torch.from_numpy(y.copy()))
            yield store.pop(int(rng.integers(len(store))))


def practice(a, dev):
    if os.path.exists(os.path.join(a.out, "DONE")):
        return print("already practised")
    import pandas as pd
    torch.manual_seed(a.seed)
    m = pd.read_csv(os.path.join(a.project, "processed", "team_repository", "CancerVerse", "manifest.csv"), dtype=str, low_memory=False)
    G = pd.read_csv(os.path.join(a.project, "outputs", "experiments", "round2", "recurrence_group.csv"), dtype=str)
    held = set(G[G.split != "train"].patient)
    m = m[(m.split == "train") & ~m.patient.isin(held)]
    files = []
    for c in m.case_id:
        for v in ("v1", "v2"):
            d = os.path.join(a.project, "processed", "cancerverse_" + v, "cases", c)
            if os.path.exists(os.path.join(d, "image.nii.gz")):
                files.append(d)
                break
    files = files[: a.limit] if a.limit else files
    print("practice on %d scans of %d training patients" % (len(files), m.patient.nunique()), flush=True)

    def step_loss(net, x):
        y = scale(x)
        n = SIDE // 8
        hide = (torch.rand(len(y), 1, n, n, n, device=y.device) < 0.6).float()
        big = F.interpolate(hide, scale_factor=8, mode="nearest")
        z = net(y * (1 - big))
        err = (z.float() - F.avg_pool3d(y, CELL)) ** 2
        w = F.interpolate(hide, scale_factor=8 // CELL, mode="nearest")
        return (err * w).sum() / w.sum().clamp(min=1)

    loop(a, Practice(), loader(Scans(files, a.seed), a.batch, a.workers), step_loss, lambda n, v: (float("nan"), float("nan")), dev)


# ---------------------------------------------------------------- prediction
@torch.no_grad()
def whole(net, vol, no_map, dev, batch=8):
    """Maps of the whole scan at 2 mm: P(new), P(already there), log radius, P(outline: tumour)"""
    size = vol.shape[1:]
    n = [max(1, math.ceil((s - SIDE) / (SIDE // 2)) + 1) for s in size]
    corners = [tuple(int(round(k * max(s - SIDE, 0) / max(m - 1, 1))) // CELL * CELL for k, s, m in zip(q, size, n))
               for q in np.ndindex(*n)]
    big = [math.ceil(max(s, SIDE) / CELL) + 1 for s in size]
    total, weight = torch.zeros(4, *big, device=dev), torch.zeros(*big, device=dev)
    ax = torch.exp(-((torch.arange(SIDE // CELL, device=dev) - SIDE / CELL / 2 + 0.5) / (SIDE / CELL / 4)) ** 2 / 2)
    w = ax[:, None, None] * ax[None, :, None] * ax[None, None] + 1e-3
    for i in range(0, len(corners), batch):
        c = corners[i:i + batch]
        x = torch.from_numpy(np.stack([window(vol, k, (0, 1, 2)) for k in c])).to(dev)
        with torch.autocast(dev.type, enabled=dev.type == "cuda"):
            p, s = net(*feed(x, no_map))
        out = torch.cat([p[:, :2].float().sigmoid(), p[:, 2:].float(), 1 - s.float().softmax(1)[:, :1]], 1)
        for k, o in zip(c, out):
            t = tuple(slice(v // CELL, v // CELL + SIDE // CELL) for v in k)
            total[(slice(None),) + t] += o * w
            weight[t] += w
    return (total / weight.clamp(min=1e-6)).cpu().numpy()


def marks(maps, size, top=60, low=0.01):
    """Peaks of P(new) -> non-overlapping marks on the full grid (uint16) and their scores."""
    from scipy import ndimage as nd
    from scipy.spatial import cKDTree
    heat, size_mm, body = maps[0], np.exp(np.clip(maps[2], 0, 4)), maps[3] >= 0.5
    peak = np.argwhere((heat == nd.maximum_filter(heat, 3)) & (heat >= low))
    peak = peak[np.argsort(-heat[tuple(peak.T)], kind="stable")]
    keep = []
    for q in peak:
        r = size_mm[tuple(q)]
        if all(((q - k) ** 2).sum() ** 0.5 * CELL > max(0.8 * max(r, size_mm[tuple(k)]), 3) for k in keep):
            keep.append(q)
        if len(keep) == top:
            break
    out, rows = np.zeros(size, np.uint16), []
    comp, k = nd.label(body)
    volume = np.bincount(comp.ravel(), minlength=k + 1) * CELL ** 3   # an "outline" above 1 litre is no tumour: use the ball instead
    comp[(volume > 1e6)[comp]] = 0
    fine = np.repeat(np.repeat(np.repeat(comp, CELL, 0), CELL, 1), CELL, 2)[: size[0], : size[1], : size[2]]
    boxes, owner, part = nd.find_objects(fine), {}, {}
    for i, q in enumerate(keep):
        c = comp[tuple(q)]
        if c:
            owner.setdefault(int(c), []).append(i)
    for c, who in owner.items():                                     # every voxel of an outline belongs to the nearest peak in it
        b = boxes[c - 1]
        v = np.argwhere(fine[b] == c) + [t.start for t in b]
        near = cKDTree(np.array([keep[i] for i in who]) * CELL + CELL / 2).query(v)[1] if len(who) > 1 else np.zeros(len(v), int)
        part.update({i: v[near == j] for j, i in enumerate(who)})
    for i, q in enumerate(keep, 1):
        r = float(size_mm[tuple(q)])
        if i - 1 in part:                                            # rough outline
            v = part[i - 1]
        else:                                                        # no outline: a ball of the predicted radius
            k = int(math.ceil(r))
            g = np.stack(np.meshgrid(*[np.arange(-k, k + 1)] * 3, indexing="ij"), -1).reshape(-1, 3)
            v = g[(g ** 2).sum(1) <= r * r] + np.array(q) * CELL + CELL // 2
            v = v[((v >= 0) & (v < np.array(size))).all(1)]
        v = v[out[tuple(v.T)] == 0] if len(v) else v
        if len(v) >= 5:
            out[tuple(v.T)] = i
            rows.append((i, float(heat[tuple(q)]), len(v)))
    return out, rows


def predict(a, dev):
    import blosc2
    import SimpleITK as sitk
    net = new_net(a).to(dev).eval()
    off = switched_off(a)
    print("switched off:", ", ".join(sorted(off | ({"look"} if a.no_look else set()))) or "nothing", flush=True)
    net.load_state_dict(torch.load(os.path.join(a.out, "model.pt"), map_location=dev, weights_only=True))
    ids = splits(a)[a.split]
    ids = ids[: a.limit] if a.limit else ids
    os.makedirs(a.to, exist_ok=True)
    S, B, t0 = [], [], time.time()
    for n, p in enumerate(ids, 1):
        vol = blosc2.open(os.path.join(a.cache, p + ".b2nd"), mode="r")
        m, rows = marks(whole(net, vol[:3], off, dev), vol.shape[1:])
        img = sitk.GetImageFromArray(m)
        r = sitk.ImageFileReader()                                   # only the grid of the scan is read from the label file
        r.SetFileName(os.path.join(a.cases, p, "lesion_label.nii.gz"))
        r.ReadImageInformation()
        if tuple(r.GetSize()) != img.GetSize():
            raise SystemExit("STOP: the cached scan and the release lie on different grids")
        img.SetSpacing(r.GetSpacing()), img.SetOrigin(r.GetOrigin()), img.SetDirection(r.GetDirection())
        sitk.WriteImage(img, os.path.join(a.to, p + "_candidates.nii.gz"), True)
        S += [(p, i, s, v) for i, s, v in rows]
        B.append((p, max([s for _, s, _ in rows], default=0.0)))
        if n % 50 == 0:
            print("  %d / %d pairs, %.1f min" % (n, len(ids), (time.time() - t0) / 60), flush=True)
    for name, head, data in (("scores.csv", ("case_id", "candidate_id", "score", "voxels"), S), ("patient_scores.csv", ("case_id", "score"), B)):
        with open(os.path.join(a.to, name), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head), w.writerows(data)
    print("done: %d pairs, %d marks" % (len(ids), len(S)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=["cache", "practice", "train", "predict"])
    ap.add_argument("--project", required=True)
    ap.add_argument("--cache")
    ap.add_argument("--memory")
    ap.add_argument("--group", help="list of pairs with their split (default: round 2's recurrence_group.csv)")
    ap.add_argument("--cases", help="folder <pair>/lesion_label.nii.gz (default: round 2's labels)")
    ap.add_argument("--out")
    ap.add_argument("--start", help="folder of a finished practice")
    ap.add_argument("--no-map", action="store_true", help="ablation: empty memory map")
    ap.add_argument("--no-gone", action="store_true", help="ablation: only the outlines of the last scan, no older places")
    ap.add_argument("--no-last", action="store_true", help="ablation: the last scan itself is not shown")
    ap.add_argument("--no-look", action="store_true", help="ablation: compare at exactly the same place only")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--steps", type=int, default=60000)
    ap.add_argument("--batch", type=int, default=6)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--every", type=int, default=1000)
    ap.add_argument("--check", type=int, default=300, help="fixed crops of known and of unseen patients")
    ap.add_argument("--limit", type=int, default=0, help="tests: only so many pairs / scans")
    ap.add_argument("--only", nargs="+", help="cache: these pairs (tests)")
    ap.add_argument("--task", type=int, default=1)
    ap.add_argument("--tasks", type=int, default=1)
    ap.add_argument("--split", choices=["train", "val", "test"])
    ap.add_argument("--to")
    a = ap.parse_args()
    R2 = os.path.join(a.project, "outputs", "experiments", "round2")
    a.cache, a.memory = a.cache or os.path.join(R2, "cache"), a.memory or os.path.join(R2, "memory")
    a.group, a.cases = a.group or os.path.join(R2, "recurrence_group.csv"), a.cases or os.path.join(R2, "labels", "maps")
    if a.what == "cache":
        return cache(a)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.backends.cudnn.benchmark = True
    {"practice": practice, "train": train, "predict": predict}[a.what](a, dev)


if __name__ == "__main__":
    main()
