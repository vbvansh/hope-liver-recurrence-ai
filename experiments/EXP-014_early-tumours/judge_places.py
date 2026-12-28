#!/usr/bin/env python3
"""EXP-014 part B, step 1 (and 3): EXP-013's judges score given places on the EARLIER scan by their shape. No training.

A place = a point on the earlier scan as aligned onto the later one (prior_on_current.nii.gz, what the blinded reader saw).
Score = 1 - P("nothing") at the place: the highest of 7 positions (the point and 3 mm to each side, because the alignment is
exact to a few mm), the mean over the given judges. The same for early and healthy places; the answers are never read here.
  --judge B  paper B's judge without own liver (trained on CancerVerse training patients). It always compares two scans; most
             places have no aligned scan before the earlier one, so every place is shown the same scan twice: a tumour then
             looks "already there", a healthy place "nothing"
  --judge A  paper A's five judges without own liver (one scan; they have never seen a CancerVerse patient)
--check: instead of places, small outlined tumours (< 20 mm) against the finder's spots on nothing, on later scans of
validation pairs (every k-th): shows that a judge used in this way tells tumours from other dark spots at all.
Output: <out>.csv = the input rows + a column per judge. Counts only on screen. CPU: ~1 min per 60 places and judge.
Usage: python -I judge_places.py --judge B --places <csv with pair_id, z, y, x> --out <csv>   (envs/totalseg)
"""
import argparse
import glob
import os
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd
import SimpleITK as sitk
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "EXP-013_own-liver-comparison"))
import judge as J  # noqa: E402
STEPS = np.array([(0, 0, 0), (3, 0, 0), (-3, 0, 0), (0, 3, 0), (0, -3, 0), (0, 0, 3), (0, 0, -3)])


def auroc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    return float(((pos[:, None] > neg[None]).mean() + 0.5 * (pos[:, None] == neg[None]).mean())) if len(pos) and len(neg) else float("nan")


def score(nets, scan, pts, twice, k, dev):
    """Highest of 7 positions of 1 - P(nothing), per judge: array (points, judges). scan: 0..255 bytes."""
    c = SimpleNamespace(scan=scan, earlier=scan if twice else None)
    q = (np.asarray(pts, float)[:, None] + STEPS[None]).reshape(-1, 3)
    return np.column_stack([1 - J.predict(n, c, q, False, dev, k)[:, 0].reshape(-1, len(STEPS)).min(1) for n in nets])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--judge", required=True, choices=["A", "B"])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--models", nargs="*", default=None, help="default: all finished <judge>_noown* of EXP-013")
    ap.add_argument("--places")
    ap.add_argument("--check", type=int, default=0, metavar="N", help="N validation pairs instead of places")
    ap.add_argument("--out")
    a = ap.parse_args()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    nets, k = [], J.CLASSES[a.judge]
    for m in a.models or sorted(glob.glob(os.path.join(a.project, "checkpoints", "EXP-013", a.judge + "_noown*"))):
        s = torch.load(os.path.join(m, "model.pt"), map_location=dev, weights_only=True)
        if (s["data"], s["variant"]) != (a.judge, "noown"):
            sys.exit("STOP: not a judge of paper %s without own liver" % a.judge)
        n = J.Judge(k).to(dev)
        n.load_state_dict(s["model"])
        nets.append(n.eval())
    print("%d judge(s) of paper %s, %s" % (len(nets), a.judge, dev), flush=True)
    if a.check:
        val = [l.strip() for l in open(os.path.join(a.project, "outputs", "experiments", "EXP-011b", "pair_release", "lists", "val.txt")) if l.strip()]
        T, H, real = [], [], ([], [])
        for name in val[:: max(1, len(val) // a.check)][: a.check]:
            c = J.Case(os.path.join(a.project, "work", "exp013", "B", name + ".npz"))
            t = c.tumours[(c.tumours[:, 4] < 3) & (c.tumours[:, 5] < 4200)][:5, :3]      # < 20 mm wide, new or already there
            h = c.spots[c.neg[:: max(1, len(c.neg) // 6)][:6], :3]
            if len(t):
                T.append(score(nets, c.scan, t, a.judge == "B", k, dev).mean(1))
            H.append(score(nets, c.scan, h, a.judge == "B", k, dev).mean(1))
        T, H = np.concatenate(T), np.concatenate(H)
        print("check on outlined tumours: %d tumours < 20 mm, %d other dark spots, AUROC %.3f; median score %.2f against %.2f" % (
            len(T), len(H), auroc(T, H), np.median(T), np.median(H)))
        return
    d = pd.read_csv(a.places)
    out = np.zeros((len(d), len(nets)))
    for pair, r in d.groupby("pair_id"):
        v = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(a.project, "outputs", "experiments", "EXP-011a", "aligned", pair, "prior_on_current.nii.gz")))
        b = np.round((np.clip(v.astype(np.float32), -200, 200) + 200) * 255 / 400).astype(np.uint8)          # as make_spots.py
        out[d.index.get_indexer(r.index)] = score(nets, b, r[["z", "y", "x"]].to_numpy(), a.judge == "B", k, dev)
    d["judge_" + a.judge] = out.mean(1)
    d.to_csv(a.out, index=False, lineterminator="\n")
    print("scored %d places of %d pairs" % (len(d), d.pair_id.nunique()))


if __name__ == "__main__":
    main()
