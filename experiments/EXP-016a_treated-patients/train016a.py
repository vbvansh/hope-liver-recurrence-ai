#!/usr/bin/env python3
"""EXP-016a: EXP-016's network, trained for the treated patients, with a yes / no answer of its own.

Ways (the only difference is which patients the second training sees):
  A  starts from EXP-016, goes on with ALL training patients (round 2 + extra pairs)
  B  starts from the practice step (no tumour labels), learns ONLY from the treated patients
  C  starts from EXP-016, goes on ONLY with the treated patients
New in all three ways: (1) a yes / no answer: "is there a new tumour in this crop?", from the coarsest comparison level and the place that
looks most like a new tumour; at prediction the highest answer of all windows is the answer for the patient. (2) more crops without a new
tumour: 40 % around a new tumour, 45 % from pairs WITHOUT any new tumour (20 % at a place where cancer is gone, 25 % anywhere in the liver),
10 % around a tumour that was already there (if there are any), 5 % anywhere. Everything else as in EXP-016 (losses, changes of the crops,
moving average, last weights are used, nothing is chosen on validation).
Steps: train --way A|B|C      predict (validation and test pairs of the cohort) -> <to>/cand_<split>/, own answer; <to>-points/ the same marks
with the old answer (score of the strongest point), to see what the own answer adds.
Usage: python -I train016a.py train --project <HOPE_ROOT> --way C --out <folder>
       python -I train016a.py predict --project <HOPE_ROOT> --out <folder> --to <outputs/experiments/RUN>
"""
import argparse
import csv
import json
import os
import sys
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "EXP-016_searcher"))
import new_model as M  # noqa: E402
from network import WIDTH, Model  # noqa: E402
WAYS = {"A": ("train_all.csv", "EXP-016-new", 15000, 1e-4), "B": ("group.csv", "EXP-016-practice", 40000, 3e-4), "C": ("group.csv", "EXP-016-new", 15000, 1e-4)}


class Answering(Model):
    def __init__(self):
        super().__init__()
        self.answer = nn.Sequential(nn.Linear(WIDTH[4] + WIDTH[1], 64), nn.GELU(), nn.Dropout(0.2), nn.Linear(64, 1))

    def forward(self, new, last, memory):
        a, b = self.encoder(new), self.encoder(last)
        c = [m(x, y, memory) for m, x, y in zip(self.compare, a[1:], b[1:])]
        x = c[3]
        for up, s in zip(self.ups, (c[2], c[1], c[0])):
            x = up(x, s)
        points = self.points(x)
        look = points[:, 0].float().flatten(1).softmax(1).to(x.dtype)                         # most weight on the most suspicious place
        seen = torch.cat([c[3].amax((2, 3, 4)), (x.flatten(2) * look[:, None]).sum(2)], 1)
        return points, self.outline(x), self.answer(seen)[:, 0]


class Crops(M.Pairs):
    """Crops of the pairs with the shares of the docstring; pairs without any new tumour are the "nothing new" pairs."""

    def __init__(self, folder, ids, seed, fixed=0):
        super().__init__(folder, ids, seed, fixed)
        self.none = [p for p in self.ids if not (self.table[p][:, 4] == 1).any()]

    def middle(self, rng, p, gone):
        v = self.vol(p)
        ch, want = (2, 2) if gone else (4, 1)
        z = np.argwhere(v[ch][::3, ::3, ::3] == want) * 3
        if not len(z) and gone:
            z = np.argwhere(v[4][::3, ::3, ::3] == 1) * 3
        return v, (z[rng.integers(len(z))] if len(z) else np.array(v.shape[1:]) // 2)

    def one(self, rng, change):
        u = rng.random()
        k = 1 if u < 0.40 else 2 if 0.85 <= u < 0.95 and self.by[2] else 0
        if k and self.by[k]:
            w = np.array([min((self.table[p][:, 4] == k).sum(), 6) for p in self.by[k]], float)
            p = self.by[k][rng.choice(len(w), p=w / w.sum())]
            t = self.table[p]
            v, c = self.vol(p), t[rng.choice(np.flatnonzero(t[:, 4] == k)), :3]
        else:
            pool = self.none if u < 0.95 and self.none else self.ids
            p = pool[rng.integers(len(pool))]
            v, c = self.middle(rng, p, u < 0.60)
        return self.finish(rng, change, v, c, p)

    def finish(self, rng, change, v, c, p):
        """crop, small shift of the last scan, centres, flips: as in M.Pairs.one"""
        S = M.SIDE
        corner = np.round(c - S / 2 + rng.uniform(-S / 3, S / 3, 3)).astype(int)
        x = M.window(v, corner, (0, 1, 2, 3))
        if change:
            x[1:3] = np.roll(x[1:3], tuple(rng.integers(-3, 4, 3)), (1, 2, 3))
        centre = np.zeros((S,) * 3, np.float32)
        for z, y, w, r, k in self.table[p]:
            q = np.array([z, y, w], int) - corner
            if ((q >= 0) & (q < S)).all() and k in (1, 2):
                centre[tuple(q)] = r if k == 1 else -r
        x = np.concatenate([x.astype(np.float32), centre[None]])
        if change:
            for ax in (1, 2, 3):
                if rng.random() < 0.5:
                    x = np.flip(x, ax)
            x = np.rot90(x, rng.integers(4), (2, 3))
        return torch.from_numpy(x.copy())


def truth(x):
    """Per crop: is there a new tumour (its centre lies inside)? and 0 weight when only a piece of a new or unsure tumour is inside"""
    yes = (x[:, 4] > 0).flatten(1).any(1)
    piece = ((x[:, 3] == 1) | (x[:, 3] == 3)).flatten(1).any(1)
    return yes.float(), (yes | ~piece).float()


def losses(out, x):
    p, s, ans = out
    a, b, c = M.losses(p, s, x)
    y, w = truth(x)
    d = (F.binary_cross_entropy_with_logits(ans.float(), y, reduction="none") * w).sum() / w.sum().clamp(min=1)
    return a + 0.5 * b + 0.5 * c + 0.5 * d, a, d


def pairs_of(a, file):
    with open(os.path.join(a.cohort, file), newline="") as f:
        rows = list(csv.DictReader(f))
    return {s: sorted(r["pair_id"] for r in rows if r["split"] == s) for s in ("train", "val", "test")}


def train(a, dev):
    if os.path.exists(os.path.join(a.out, "DONE")):
        return print("already trained")
    file, start, steps, lr = WAYS[a.way]
    a.steps, a.lr = a.steps or steps, lr
    torch.manual_seed(a.seed)
    L = pairs_of(a, file)
    if a.limit:
        L = {k: v[:: max(1, len(v) // a.limit)][: a.limit] for k, v in L.items()}
    net = Answering()
    w = torch.load(os.path.join(a.project, "checkpoints", start, "model.pt"), map_location="cpu", weights_only=True)
    if a.way == "B":
        net.encoder.load_state_dict({k[len("encoder."):]: v for k, v in w.items() if k.startswith("encoder.")})
    else:
        r = net.load_state_dict(w, strict=False)
        if r.unexpected_keys or any(not k.startswith("answer.") for k in r.missing_keys):
            raise SystemExit("STOP: EXP-016's weights do not fit")
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "settings.json"), "w") as f:
        json.dump({k: str(v) for k, v in vars(a).items()}, f, indent=1)
    data, known, unseen = Crops(a.cache, L["train"], a.seed), Crops(a.cache, pairs_of(a, "group.csv")["train"][: a.limit or None], 7, a.check), Crops(a.cache, L["val"], 7, a.check)
    print("way %s: starts from %s; %d training pairs (%d with a new tumour, %d with nothing new), validation %d; %d steps, learning rate %g" % (
        a.way, start, len(L["train"]), len(data.by[1]), len(data.none), len(L["val"]), a.steps, lr), flush=True)

    def step_loss(m, x):
        with torch.autocast(dev.type, enabled=False):
            x = M.turn(x.float())
        g = 1 + 0.1 * torch.randn(len(x), 2, 1, 1, 1, device=x.device)
        n, l, mem = M.feed(x, False)
        n = n * g[:, :1] + 0.1 * torch.randn(len(x), 1, 1, 1, 1, device=x.device) + 0.08 * torch.rand(1, device=x.device) * torch.randn_like(n)
        l = l * g[:, 1:] + 0.1 * torch.randn(len(x), 1, 1, 1, 1, device=x.device) + 0.08 * torch.rand(1, device=x.device) * torch.randn_like(l)
        return losses(m(n, l, mem), x)[0]
    probe = Answering().to(dev).eval()

    @torch.no_grad()
    def check(m, avg):
        probe.load_state_dict(avg.w)
        out = []
        for d in (known, unseen):
            v = []
            for x in M.loader(d, a.batch, min(a.workers, 4)):
                x = x.to(dev).float()
                with torch.autocast(dev.type, enabled=dev.type == "cuda"):
                    y = probe(*M.feed(x, False))
                v.append([t.item() for t in losses(y, x)[1:]])
            out.append(np.mean(v, 0))
        print("   yes / no answer, loss: known patients %.3f, unseen patients %.3f (guessing about 0.69)" % (out[0][1], out[1][1]), flush=True)
        return float(out[0][0]), float(out[1][0])
    M.loop(a, net, M.loader(data, a.batch, a.workers), step_loss, check, dev)


class Listening:
    """M.whole wants points and outline; the yes / no answers of the windows are kept here"""

    def __init__(self, net):
        self.net, self.answers = net, []

    def __call__(self, *x):
        p, s, y = self.net(*x)
        self.answers.append(y.float().sigmoid().cpu())
        return p, s


@torch.no_grad()
def predict(a, dev):
    import blosc2
    import SimpleITK as sitk
    net = Answering().to(dev).eval()
    net.load_state_dict(torch.load(os.path.join(a.out, "model.pt"), map_location=dev, weights_only=True))
    for split in ("val", "test"):
        ids, to, t0 = pairs_of(a, "group.csv")[split], os.path.join(a.to, "cand_" + split), time.time()
        ids = ids[: a.limit] if a.limit else ids
        os.makedirs(to, exist_ok=True)
        rows, own, points = [], [], []
        for p in ids:
            vol = blosc2.open(os.path.join(a.cache, p + ".b2nd"), mode="r")
            ear = Listening(net)
            m, r = M.marks(M.whole(ear, vol[:3], False, dev), vol.shape[1:])
            img = sitk.GetImageFromArray(m)
            h = sitk.ImageFileReader()
            h.SetFileName(os.path.join(a.cohort, "release", "cases", p, "lesion_label.nii.gz"))
            h.ReadImageInformation()
            if tuple(h.GetSize()) != img.GetSize():
                raise SystemExit("STOP: the cached scan and the release lie on different grids")
            img.SetSpacing(h.GetSpacing()), img.SetOrigin(h.GetOrigin()), img.SetDirection(h.GetDirection())
            sitk.WriteImage(img, os.path.join(to, p + "_candidates.nii.gz"), True)
            rows += [(p, i, s, v) for i, s, v in r]
            own.append((p, float(torch.cat(ear.answers).max()))), points.append((p, max([s for _, s, _ in r], default=0.0)))
        other = os.path.join(a.to.rstrip("/") + "-points", "cand_" + split)
        os.makedirs(other, exist_ok=True)
        for folder, answers in ((to, own), (other, points)):
            for name, head, data in (("scores.csv", ("case_id", "candidate_id", "score", "voxels"), rows), ("patient_scores.csv", ("case_id", "score"), answers)):
                with open(os.path.join(folder, name), "w", newline="") as f:
                    w = csv.writer(f, lineterminator="\n")
                    w.writerow(head), w.writerows(data)
        for p in ids:
            d = os.path.join(other, p + "_candidates.nii.gz")
            if not os.path.lexists(d):
                os.symlink(os.path.relpath(os.path.join(to, p + "_candidates.nii.gz"), other), d)
        print("%s: %d pairs, %d marks, %.1f min" % (split, len(ids), len(rows), (time.time() - t0) / 60), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=["train", "predict"])
    ap.add_argument("--project", required=True)
    ap.add_argument("--way", choices=sorted(WAYS))
    ap.add_argument("--out", required=True)
    ap.add_argument("--to")
    ap.add_argument("--cohort")
    ap.add_argument("--cache")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--steps", type=int, default=0, help="0 = the number of the way")
    ap.add_argument("--batch", type=int, default=6)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--every", type=int, default=1000)
    ap.add_argument("--check", type=int, default=300)
    ap.add_argument("--limit", type=int, default=0, help="tests: only so many pairs")
    a = ap.parse_args()
    E = os.path.join(a.project, "outputs", "experiments")
    a.cohort, a.cache = a.cohort or os.path.join(E, "cohort"), a.cache or os.path.join(E, "round2", "cache")
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.backends.cudnn.benchmark = True
    {"train": train, "predict": predict}[a.what](a, dev)


if __name__ == "__main__":
    main()
