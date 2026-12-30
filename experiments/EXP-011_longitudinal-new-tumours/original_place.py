#!/usr/bin/env python3
"""Did the cancer come back at its original place? For every pair "tumour, clean, tumour again" (recurrence_group.csv, column back).

How: every new tumour is followed back scan by scan through the stored alignments (align_pairs.py: affine, B-spline, start shift; a
point of the later scan is mapped onto the earlier scan) to every earlier scan with an outlined tumour; mm = smallest distance between
the new tumour and an earlier one (edge to edge). Local recurrence = at most 10 mm, else elsewhere. Checked on 12 training pairs: all
points of an aligned tumour land inside the original outline. With --random N also N random liver points per pair (chance level).
Limits: the tumour may only have been left without an outline on the scan in between; alignment after surgery is less exact.
Output: --out/original_place_<split>.csv (pair, patient, split, tumour [negative = random point], mm; not in git); prints counts only.
Usage: python -I original_place.py --project <HOPE_ROOT> --split train --out <HOPE_ROOT>/outputs/experiments/round2 [--random 300]
"""
import argparse
import os
import re

import numpy as np
import pandas as pd
import SimpleITK as sitk
from scipy.spatial import cKDTree


def parameters(path):
    return dict(m.groups() for m in (re.match(r"\((\w+) (.*)\)\s*$", line) for line in open(path)) if m)


def numbers(text):
    return [float(x) for x in text.split()]


class Back:
    """Points (mm) of a pair's later scan -> the same places on its earlier scan."""

    def __init__(self, folder):
        a, b, c = (parameters(os.path.join(folder, f)) for f in ("affine.txt", "bspline.txt", "shift.txt"))
        p = numbers(a["TransformParameters"])
        self.affine = sitk.AffineTransform(3)
        self.affine.SetMatrix(p[:9])
        self.affine.SetTranslation(p[9:])
        self.affine.SetCenter(numbers(a["CenterOfRotationPoint"]))
        n = [int(x) for x in numbers(b["GridSize"])]
        grids = [sitk.GetImageFromArray(g) for g in np.array(numbers(b["TransformParameters"])).reshape(3, n[2], n[1], n[0])]
        for g in grids:
            g.SetSpacing(numbers(b["GridSpacing"]))
            g.SetOrigin(numbers(b["GridOrigin"]))
            g.SetDirection(numbers(b["GridDirection"]))
        self.bend = sitk.BSplineTransform(grids, 3)
        self.shift = np.array(numbers(c["TransformParameters"]))

    def __call__(self, points):
        return np.array([np.array(self.bend.TransformPoint(self.affine.TransformPoint(tuple(map(float, q))))) + self.shift for q in points])


def points(img, mask, n, rng):
    z = np.argwhere(mask)
    z = z[rng.choice(len(z), min(n, len(z)), replace=False)]
    return np.array([img.TransformContinuousIndexToPhysicalPoint(tuple(map(float, q[::-1]))) for q in z])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", required=True)
    ap.add_argument("--split", required=True, choices=["train", "val", "test"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--random", type=int, default=0)
    a = ap.parse_args()
    R2 = os.path.join(a.project, "outputs", "experiments", "round2")
    aligned = os.path.join(a.project, "outputs", "experiments", "EXP-011a", "aligned")
    pairs = pd.read_csv(os.path.join(R2, "pairs", "pairs.csv"), dtype=str, low_memory=False)
    group = pd.read_csv(os.path.join(R2, "recurrence_group.csv"), dtype=str)
    tumours = pd.read_csv(os.path.join(R2, "labels", "tumours.csv"), dtype={"pair_id": str})
    by_scan = {r.current_scan: r for r in pairs.itertuples()}
    current = pairs.set_index("pair_id").current_scan
    case = lambda r, scan, f: os.path.join(a.project, "processed", "cancerverse_%s" % r.version, "cases", scan, f)  # noqa: E731
    rng, rows = np.random.default_rng(0), []
    use = group[(group.back == "True") & (group.new.astype(int) > 0) & (group.split == a.split)]
    for g in use.itertuples():
        r = by_scan[current[g.pair_id]]
        img = sitk.ReadImage(os.path.join(R2, "labels", "maps", g.pair_id, "lesion_instances.nii.gz"))
        ids = sitk.GetArrayFromImage(img)
        new = tumours[(tumours.pair_id == g.pair_id) & (tumours.label == "new")].tumour_id.astype(int)
        q = {i: points(img, ids == i, 80, rng) for i in new if (ids == i).any()}
        if a.random:
            liver = sitk.ReadImage(case(r, r.current_scan, "liver.nii.gz"))
            q.update({-1 - k: p[None] for k, p in enumerate(points(liver, sitk.GetArrayFromImage(liver) > 0, a.random, rng))})
        best, seen = {i: np.inf for i in q}, 0
        while r is not None and os.path.exists(os.path.join(aligned, r.pair_id, "bspline.txt")):
            back = Back(os.path.join(aligned, r.pair_id))
            q = {i: back(p) for i, p in q.items()}
            f = case(r, r.prior_scan, "lesion_instances.nii.gz")
            if r.prior_outlined == "True" and os.path.exists(f):
                old = sitk.ReadImage(f)
                mask = sitk.GetArrayFromImage(old) > 0
                if mask.any():
                    seen += 1
                    tree = cKDTree(points(old, mask, 4000, rng))
                    best = {i: min(best[i], tree.query(p)[0].min()) for i, p in q.items()}
            r = by_scan.get(r.prior_scan)
        rows += [(g.pair_id, g.patient, g.split, i, d if seen else np.nan) for i, d in best.items()]
    T = pd.DataFrame(rows, columns=["pair_id", "patient", "split", "tumour", "mm"])
    T.to_csv(os.path.join(a.out, "original_place_%s.csv" % a.split), index=False, lineterminator="\n")
    for name, t in (("returning tumours", T[T.tumour > 0]), ("random liver points", T[T.tumour < 0])):
        k = t.dropna(subset=["mm"])
        if len(k):
            print("%-5s %s: %d followed back (%d not possible), within 10 mm of the original cancer %d = %.0f %%" % (
                a.split, name, len(k), len(t) - len(k), (k.mm <= 10).sum(), 100 * (k.mm <= 10).mean()))


if __name__ == "__main__":
    main()
