#!/usr/bin/env python3
"""EXP-014 part A, step 1: look at the same place one scan earlier (no training, saved results only).

For a patient's consecutive scans t1 -> t2 with a stored alignment (EXP-011a), validation and test patients:
  tumours  every NEW tumour of t2 (rule D4: no outline within 10 mm on t1) and how dark its place already was on t1:
           (mean inside - median of a ring of liver around it) / noise of the ring, on the aligned t1 scan; the same measure
           for up to 6 healthy places of the same pair (same shape, no outline near them on t1 or t2). Only pairs with both
           scans portal-venous and a stored aligned scan;
  marks    when model B (EXP-011b) has scored t1 as the later scan of the pair before (t0 -> t1): its "new tumour" marks on
           t1 that touch no outline of t1 (3 mm) are carried onto t2 with the stored alignment. Does a new tumour of t2 lie
           there (3 mm)? Luck = 30 random liver places of t1 with the marks' sizes, carried in the same way.
With --train (part B, step 3): the same darkness measure for the TRAINING patients (the pairs EXP-013's paper-B judge was
trained on), no marks; default output <HOPE_ROOT>/outputs/experiments/EXP-014/measure_train/.
With --helper (check before step 5, 29 Dec 2026): only the marks part, VALIDATION pairs only, with the marks of model B + helper
(EXP-013's finder and judge, saved in EXP-013/B_clean) instead of model B's; output .../EXP-014/measure_helper/.
The model never sees t2 for this: its marks on t1 were made from t0 and t1 only.
Check per pair: t1's outlines carried by this code must equal the stored carried outlines (Dice >= 0.99, else the pair fails).

Outputs (--out, default <HOPE_ROOT>/outputs/experiments/EXP-014/measure/): tumours_<task>.csv, places_<task>.csv,
marks_<task>.csv, pairs_<task>.csv (one row per pair with its status; every task writes only its own files). ~40 s per pair,
1 GB. Logs: counts only. Usage: python -I measure.py --task K --tasks N [--limit n]
"""
import argparse
import csv
import os
import sys
import time

import numpy as np
import pandas as pd
import SimpleITK as sitk
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "EXP-011_longitudinal-new-tumours"), os.path.join(HERE, "..", "..", "data_pipeline", "steps")]
import align_pairs as AP  # noqa: E402
import register_plc as RP  # noqa: E402
TOL, N_RANDOM, N_PLACES, MIN_SCORE = 3, 30, 6, 0.05
PV = "portal_venous"
TCOL = ["pair_id", "version", "patient", "split", "set", "gap_days", "tumour_id", "mm", "stratum", "z", "y", "x", "dark_now", "dark_before",
        "t1_scored", "early_score"]
PCOL = ["pair_id", "patient", "split", "tumour_id", "z", "y", "x", "dark_now", "dark_before"]
MCOL = ["pair_id", "scored_pair", "version", "patient", "split", "gap_days", "kind", "score", "voxels", "becomes_tumour", "t2_new_tumours"]


def read(p):
    return sitk.GetArrayFromImage(sitk.ReadImage(p))


def contrast(vols, mask, corner, liver, outlines):
    """(mean in the shape - ring median) / ring noise for each volume, the shape's corner at `corner`; None when it does
    not fit or too little liver lies around it."""
    P = 8
    lo = [max(0, c - P) for c in corner]
    hi = [min(n, c + m + P) for c, m, n in zip(corner, mask.shape, liver.shape)]
    s = tuple(slice(a, b) for a, b in zip(lo, hi))
    m = np.zeros([b - a for a, b in zip(lo, hi)], bool)
    m[tuple(slice(c - a, c - a + n) for c, a, n in zip(corner, lo, mask.shape))] = mask
    ring = nd.binary_dilation(m, iterations=7) & ~nd.binary_dilation(m, iterations=2) & liver[s] & ~outlines[s]
    if ring.sum() < 60:
        return None
    out = []
    for v in vols:
        w = v[s]
        r = w[ring]
        med = np.median(r)
        out.append(float((w[m].mean() - med) / max(3.0, 1.4826 * np.median(np.abs(r - med)))))
    return out


def centre(mask, corner):
    p = np.argwhere(mask)
    return (p[((p - p.mean(0)) ** 2).sum(1).argmin()] + corner).tolist()


def visibility(pr, lab, ins, adir, scan2, sizes, rng):
    """Rows for new tumours and healthy places of one pair."""
    now, was = (nd.gaussian_filter(read(p).astype(np.float32), 0.7) for p in (scan2 + "image.nii.gz", adir + "prior_on_current.nii.gz"))
    before = read(adir + "prior_label_on_current.nii.gz") > 0
    outl = (lab > 0) | before
    liver = (read(adir + "prior_liver_on_current.nii.gz") > 0) | (lab > 0)
    free = liver & ~nd.binary_dilation(outl, iterations=5)
    grid = np.argwhere(free[::3, ::3, ::3]) * 3
    T, H = [], []
    for i, b in enumerate(nd.find_objects(ins), 1):
        if b is None:
            continue
        m = ins[b] == i
        if np.bincount(lab[b][m]).argmax() != 1:
            continue
        c = tuple(x.start for x in b)
        v = contrast((now, was), m, c, liver, outl)
        mm, st = sizes.get(i, ("", ""))
        T.append([i, mm, st, *centre(m, c), *(v or ("", ""))])
        n = 0
        if v is None or not len(grid):
            continue
        for _ in range(60):
            if n == N_PLACES:
                break
            q = tuple(int(a - k // 2) for a, k in zip(grid[rng.integers(len(grid))], m.shape))
            if min(q) < 0 or any(a + k > s for a, k, s in zip(q, m.shape, free.shape)):
                continue
            if free[tuple(slice(a, a + k) for a, k in zip(q, m.shape))][m].mean() <= 0.95:
                continue
            u = contrast((now, was), m, q, liver, outl)
            if u:
                H.append([i, *centre(m, q), *u])
                n += 1
    return T, H


def carry(itk, pr, cand_dir, first, scores, lab2, ins2, adir, scan1, scan2, rng, least=MIN_SCORE):
    """Model B's free marks and random places of t1 on t2: rows, and per new t2 tumour the best mark score there."""
    ref = sitk.ReadImage(scan1 + "liver.nii.gz", sitk.sitkUInt8)
    liver = sitk.GetArrayFromImage(ref) > 0
    lab_p = scan1 + "lesion_label.nii.gz"
    lab = read(lab_p) if os.path.exists(lab_p) else np.zeros(liver.shape, np.uint8)
    near = nd.binary_dilation(lab > 0, iterations=3) if lab.any() else lab > 0
    cand = read(os.path.join(cand_dir, first + "_candidates.nii.gz"))
    ids, meta, k, radii = np.zeros(liver.shape, np.uint16), {}, 0, []
    for i, b in enumerate(nd.find_objects(cand), 1):
        if b is None or scores.get(i, 0) < least:
            continue
        m = cand[b] == i
        if near[b][m].any():
            continue
        k += 1
        ids[b][m] = k
        meta[k] = ("mark", scores[i], int(m.sum()))
        radii.append(max(2.0, (3 * m.sum() / 4 / np.pi) ** (1 / 3)))
    free, n = np.argwhere(liver & ~near), 0
    for q in free[rng.permutation(len(free))[:600]]:
        if n == N_RANDOM:
            break
        r = (radii or [4.0])[n % max(1, len(radii))]
        a = int(r) + 1
        g = np.ogrid[tuple(slice(-a, a + 1) for _ in range(3))]
        ball = tuple((np.argwhere(sum(x * x for x in g) <= r * r) - a + q).T)
        if any((x < 0).any() or (x >= s).any() for x, s in zip(ball, ids.shape)) or ids[ball].any() or near[ball].any():
            continue
        k, n = k + 1, n + 1
        ids[ball] = k
        meta[k] = ("random", "", len(ball[0]))
    f_liv = sitk.ReadImage(scan2 + "liver.nii.gz", sitk.sitkUInt8)
    shift = RP.centre_mm(ref) - RP.centre_mm(f_liv)                       # as align_pairs.py: t1's grid moved by -shift
    po = itk.ParameterObject.New()
    for f in ("affine.txt", "bspline.txt"):
        po.AddParameterFile(adir + f)
    maps = [po.GetParameterMap(i) for i in range(po.GetNumberOfParameterMaps())]

    def warp(a):
        im = sitk.GetImageFromArray(a)
        im.CopyInformation(ref)
        im.SetOrigin(tuple(float(v) for v in np.array(ref.GetOrigin()) - shift))
        return np.round(AP.warp(itk, maps, im, nearest=True)).astype(np.int32)

    if lab.any() and os.path.exists(adir + "prior_label_on_current.nii.gz"):
        a, b = warp((lab > 0).astype(np.uint8)) > 0, read(adir + "prior_label_on_current.nii.gz") > 0
        if a.any() or b.any():
            d = 2 * (a & b).sum() / (a.sum() + b.sum())
            if d < 0.95:                                                  # reviewed outlines may differ slightly (v2 batch 2)
                raise RuntimeError("carried outlines differ from the stored ones (Dice %.3f)" % d)
    w = warp(ids) if k else np.zeros(lab2.shape, np.int32)
    new = lab2 == 1
    zone = nd.binary_dilation(new, iterations=TOL) if new.any() else new
    size, hit = np.bincount(w.ravel(), minlength=k + 1), np.bincount(w[zone], minlength=k + 1)
    M = [[kind, s, v, bool(hit[i])] for i, (kind, s, v) in meta.items() if size[i] >= max(3, 0.2 * v)]
    best = {}
    for i, b in enumerate(nd.find_objects(ins2), 1):
        if b is None or not (lab2[b][ins2[b] == i] == 1).any():
            continue
        b = tuple(slice(max(0, s.start - TOL - 1), s.stop + TOL + 1) for s in b)
        z = nd.binary_dilation(ins2[b] == i, iterations=TOL)
        best[i] = max([meta[j][1] for j in np.unique(w[b][z]) if j and meta[j][0] == "mark"], default=0.0)
    return M, best


def work_train(P):
    """The training pairs of EXP-011b + EXP-012 (reliable alignment, both scans portal-venous); no scored pair before."""
    E = os.path.join(P, "outputs", "experiments")
    p = pd.read_csv(os.path.join(E, "EXP-011a", "pairs", "pairs.csv")).set_index("pair_id", drop=False)
    out = []
    for rel in (os.path.join(E, "EXP-011b", "pair_release"), os.path.join(E, "EXP-012", "train_added")):
        m = pd.read_csv(os.path.join(rel, "manifest.csv"))
        for i in m[m.split == "train"].case_id:
            r = p.loc[i]
            if r.split != "train":
                raise SystemExit("STOP: a pair of the training list belongs to another split")
            out.append((r, os.path.join(rel, "cases", i), None, {}))
    return out


def work(P, helper=False):
    """Every aligned t1 -> t2 pair of validation / test patients, and the scored pair t0 -> t1 before it (if any)."""
    E = os.path.join(P, "outputs", "experiments")
    p = pd.read_csv(os.path.join(E, "EXP-011a", "pairs", "pairs.csv"))
    p = p[p.split.isin(["val", "test"]) & p.set.isin(["main", "other_phase", "prior_not_outlined", "gone", "clean"])]
    adir = os.path.join(E, "EXP-011a", "aligned")
    p = p[[os.path.exists(os.path.join(adir, i, "bspline.txt")) and os.path.exists(os.path.join(adir, i, "prior_instances_on_current.nii.gz")) for i in p.pair_id]]
    C11, C12 = (os.path.join(E, x, "eval", "views", "candidates", "EXP-011b-B") for x in ("EXP-011b", "EXP-012"))
    src = {}
    marks = [os.path.join(E, "EXP-013", "B_clean", "cand", "joined_noown")] if helper else [os.path.join(C12, "new_valall"), os.path.join(C11, "new_test"), os.path.join(C11, "new_extra")]
    for folder in marks:
        for r in csv.DictReader(open(os.path.join(folder, "patient_scores.csv"))):
            src[r["case_id"]] = folder
    everything = pd.read_csv(os.path.join(E, "EXP-011a", "pairs", "pairs.csv")).set_index("pair_id")
    first = {}
    for i in src:
        s = everything.current_scan[i]
        if s in first:
            raise SystemExit("STOP: a scan is the later scan of two scored pairs")
        first[s] = i
    # unreliable alignments are left out, as in EXP-011 (labels/pairs.csv; the extra releases hold reliable pairs only)
    lp = pd.read_csv(os.path.join(E, "EXP-011a", "labels", "pairs.csv")).set_index("pair_id").unreliable.astype(bool).to_dict()
    maps = [os.path.join(E, "EXP-011b", "extra_release", "cases"), os.path.join(E, "EXP-012", "val_added", "cases"), os.path.join(E, "EXP-011a", "labels", "maps")]
    out = []
    for r in p.itertuples():
        m = next((os.path.join(d, r.pair_id) for d in maps if os.path.exists(os.path.join(d, r.pair_id, "lesion_label.nii.gz"))), None)
        if m is None or lp.get(r.pair_id, False):
            continue
        if not helper or (r.split == "val" and r.prior_scan in first):
            out.append((r, m, first.get(r.prior_scan), src))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--out", default=None)
    ap.add_argument("--train", action="store_true", help="part B: training patients, darkness only")
    ap.add_argument("--helper", action="store_true", help="marks of model B + helper on validation pairs, no darkness")
    ap.add_argument("--task", type=int, default=1)
    ap.add_argument("--tasks", type=int, default=1)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    P = a.project
    E = os.path.join(P, "outputs", "experiments")
    out = a.out or os.path.join(E, "EXP-014", "measure_train" if a.train else "measure_helper" if a.helper else "measure")
    os.makedirs(out, exist_ok=True)
    todo = work_train(P) if a.train else work(P, a.helper)
    if a.task == 1:
        print("pairs in all: %d (training %d, validation %d, test %d), with a scored scan before: %d" % (
            len(todo), sum(t[0].split == "train" for t in todo), sum(t[0].split == "val" for t in todo), sum(t[0].split == "test" for t in todo), sum(bool(t[2]) for t in todo)))
    mine = todo[a.task - 1:: a.tasks]
    mine = mine[: a.limit] if a.limit else mine
    import itk
    itk.MultiThreaderBase.SetGlobalDefaultNumberOfThreads(2)
    cache, L = {}, {}
    fh = {n: open(os.path.join(out, "%s_%d.csv" % (n, a.task)), "w", newline="") for n in ("tumours", "places", "marks", "pairs")}
    W = {n: csv.writer(f, lineterminator="\n") for n, f in fh.items()}
    for n, c in (("tumours", TCOL), ("places", PCOL), ("marks", MCOL), ("pairs", ["pair_id", "split", "scored", "status", "seconds"])):
        W[n].writerow(c)
    bad = 0
    for pr, mdir, first, src in mine:
        t0 = time.time()
        rng = np.random.default_rng(int(pr.pair_id.split("-")[-1]))
        cases = os.path.join(P, "processed", "cancerverse_%s" % pr.version, "cases") + "/"
        scan1, scan2, adir = cases + pr.prior_scan + "/", cases + pr.current_scan + "/", os.path.join(E, "EXP-011a", "aligned", pr.pair_id) + "/"
        try:
            lab, ins = read(os.path.join(mdir, "lesion_label.nii.gz")), read(os.path.join(mdir, "lesion_instances.nii.gz"))
            if pr.version not in L:
                L[pr.version] = pd.read_csv(os.path.join(P, "processed", "cancerverse_%s" % pr.version, "lesions.csv")).set_index("case_id")
            s = L[pr.version].loc[[pr.current_scan]] if pr.current_scan in L[pr.version].index else L[pr.version].iloc[:0]
            sizes = {int(k): (d, q) for k, d, q in zip(s.lesion_id, s.inplane_max_diameter_mm, s.size_stratum)}
            T, H, M, best = [], [], [], None
            if not a.helper and pr.prior_phase == pr.current_phase == PV and os.path.exists(adir + "prior_on_current.nii.gz"):
                T, H = visibility(pr, lab, ins, adir, scan2, sizes, rng)
            else:
                T = [[i, *sizes.get(int(i), ("", "")), "", "", "", "", ""] for i in np.unique(ins[lab == 1]) if i]
            if first:
                folder = src[first]
                if folder not in cache:
                    cache[folder] = {}
                    for r in csv.DictReader(open(os.path.join(folder, "scores.csv"))):
                        cache[folder].setdefault(r["case_id"], {})[int(r["candidate_id"])] = float(r["score"])
                M, best = carry(itk, pr, folder, first, cache[folder].get(first, {}), lab, ins, adir, scan1, scan2, rng, 0.01 if a.helper else MIN_SCORE)
            n_new = len(T)
            W["tumours"].writerows([[pr.pair_id, pr.version, pr.patient, pr.split, pr.set, pr.gap_days, *t, bool(first), "" if best is None else best.get(int(t[0]), 0.0)] for t in T])
            W["places"].writerows([[pr.pair_id, pr.patient, pr.split, *h] for h in H])
            W["marks"].writerows([[pr.pair_id, first, pr.version, pr.patient, pr.split, pr.gap_days, *m, n_new] for m in M])
            st = "ok"
        except Exception as e:  # recorded; the task goes on
            st, bad = "failed: %s: %s" % (type(e).__name__, str(e)[:120]), bad + 1
        W["pairs"].writerow([pr.pair_id, pr.split, bool(first), st, round(time.time() - t0, 1)])
        for f in fh.values():
            f.flush()
    for f in fh.values():
        f.close()
    print("done: %d pairs, %d failed" % (len(mine), bad))


if __name__ == "__main__":
    main()
