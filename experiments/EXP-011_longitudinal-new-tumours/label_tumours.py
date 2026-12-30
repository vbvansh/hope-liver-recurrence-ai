#!/usr/bin/env python3
"""EXP-011a step 4: label every tumour of the later ("current") scan of a pair as new / already there / unsure.

What, per aligned pair (step 2 files: the earlier scan's tumour ids, labels and "covered" mask warped onto the current
grid; only pairs whose warped files are stored, i.e. the main set), for every counted tumour of the current scan
(class 1 on the 1 mm grid, lesion_id = instance id):
  * overlap with every aligned earlier tumour: IoU, and the overlap as a share of the smaller of the two;
  * distance (mm) from the tumour to the nearest aligned earlier tumour voxel; share of the tumour that the earlier
    scan covers; whether it touches an earlier "ignore" region (fragments, outlines rejected in the review);
  * rule D4 (14 Dec 2026), in this order:
      pair unreliable -> unsure   (alignment flagged by step 2 and not judged "good" by the data lead, or judged
                                   "poor" / "unusable" in review_sheet.csv)
      IoU >= 0.1 or overlap >= 10 % of the smaller tumour -> already there
      not fully covered by the earlier scan -> unsure
      touches an earlier ignore region -> unsure
      more than 10 mm from every earlier tumour -> new
      otherwise (0-10 mm, no real overlap) -> unsure
  * sizes: in-plane maximum diameter on the native current scan (release lesions.csv); for "already there" also the
    volume ratio current / matched earlier tumour (on the current grid). Earlier tumours that match no current tumour
    (inside the covered area) are counted per pair as "gone".
Outputs (--out, default <HOPE_ROOT>/outputs/experiments/EXP-011a/labels/): tumours.csv (one row per current tumour),
pairs.csv (counts per pair; pair_label = new (>= 1 new tumour) / none (only already-there tumours) / unsure_only),
maps/<pair_id>/{lesion_label,lesion_instances}.nii.gz on the current grid (1 = new, 2 = already there, 3 = unsure or
a current ignore region; instance ids kept for classes 1-2, so scorer 1.3 scores "new" with --positive 1 and all
current tumours with --positive 1,2), summary.md (counts only). Rerunning recomputes everything (same result).
The v2 outline reviews (decisions.csv per batch) are applied to both scans' maps here as well (ignored outline ->
class 3, id 0), so pairs aligned before their batch's review was applied, or labelled before the relabel job, are
still labelled with the reviewed outlines.
Pairs of the sets gone and clean (round 2; the later scan was reviewed, no liver tumour, so it has no tumour files) get
all-zero maps on the scan's grid, as in make_extra_tests.py.

Usage: python -I label_tumours.py [--only V1-00012 ...] [--out <dir>]
"""
import argparse
import csv
import glob
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import SimpleITK as sitk
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cv_tables  # noqa: E402  (counted tumours of v1 and v2)
IOU_MIN, SHARE_MIN, NEW_MM = 0.1, 0.1, 10.0
TCOLS = ["pair_id", "version", "set", "split", "current_scan", "tumour_id", "label", "reason", "inplane_max_diameter_mm",
         "size_stratum", "voxels", "best_iou", "best_share_of_smaller", "distance_mm", "covered_share", "touches_prior_ignore",
         "matched_prior_id", "volume_ratio"]


def arr(path):
    return sitk.GetArrayFromImage(sitk.ReadImage(path))


def save(a, ref, path):
    img = sitk.GetImageFromArray(a)
    img.CopyInformation(ref)
    part = path[:-7] + ".part%d.nii.gz" % os.getpid()
    sitk.WriteImage(img, part, True)
    os.replace(part, path)


def review_calls(aligned):
    p = os.path.join(aligned, "review_sheet.csv")
    if not os.path.exists(p):
        return {}
    col = [c for c in next(csv.reader(open(p))) if c.startswith("your_call")][0]
    return {r["pair_id"]: r[col].strip().lower() for r in csv.DictReader(open(p)) if r[col].strip()}


def apply_review(ins, lab, ids):
    """Outlines the data lead set to ignore -> class 3, instance id 0 (what the relabel job does to the case files).
    Needed for tumour maps aligned before their batch's review was applied (v2 batch 2: aligned 18 Dec, reviewed
    22 Dec); a no-op when the files already carry the review."""
    if ids:
        m = np.isin(ins, sorted(ids))
        lab[m], ins[m] = 3, 0


def label_pair(pr, qc, call, project, aligned, out_maps, les, ignored=None):
    ignored = ignored or {}
    cdir = os.path.join(project, "processed", "cancerverse_%s" % pr.version, "cases", pr.current_scan)
    adir = os.path.join(aligned, pr.pair_id)
    counted = les[(les.case_id == pr.current_scan) & les.in_release]
    if os.path.exists(os.path.join(cdir, "lesion_instances.nii.gz")):
        ref = sitk.ReadImage(os.path.join(cdir, "lesion_instances.nii.gz"))
        cur_ins, cur_lab = sitk.GetArrayFromImage(ref), arr(os.path.join(cdir, "lesion_label.nii.gz"))
    else:                                                   # tumour gone / clean: the later scan has no tumour files
        if pr.set not in ("gone", "clean") or len(counted):
            sys.exit("STOP: no tumour map although the later scan of a '%s' pair should have one" % pr.set)
        ref = sitk.ReadImage(os.path.join(cdir, "image.nii.gz"))
        cur_ins, cur_lab = (np.zeros(ref.GetSize()[::-1], t) for t in (np.uint16, np.uint8))
    pri_ins, pri_lab = arr(os.path.join(adir, "prior_instances_on_current.nii.gz")), arr(os.path.join(adir, "prior_label_on_current.nii.gz"))
    apply_review(cur_ins, cur_lab, ignored.get(pr.current_scan))
    apply_review(pri_ins, pri_lab, ignored.get(pr.prior_scan))
    covered = arr(os.path.join(adir, "covered.nii.gz")) > 0
    unreliable = (call in ("poor", "unusable")) or (isinstance(qc.flag, str) and qc.flag and call != "good")
    why_unrel = ("alignment judged %s" % call) if call in ("poor", "unusable") else "alignment flagged, not judged good"
    dist = ndimage.distance_transform_edt(pri_ins == 0) if (pri_ins > 0).any() else None
    pri_ids, pri_n = np.unique(pri_ins[pri_ins > 0], return_counts=True)
    pri_size = dict(zip(pri_ids.tolist(), pri_n.tolist()))
    rows, out_lab, out_ins, matched = [], np.where(cur_lab == 3, 3, 0).astype(np.uint8), np.zeros(cur_ins.shape, np.uint16), set()
    for _, t in counted.iterrows():
        m = cur_ins == int(t.lesion_id)
        n = int(m.sum())
        if n == 0:
            continue
        ov_ids, ov_n = np.unique(pri_ins[m & (pri_ins > 0)], return_counts=True)
        best_iou, best_share, best_id = 0.0, 0.0, ""
        for j, inter in zip(ov_ids.tolist(), ov_n.tolist()):
            iou = inter / (n + pri_size[j] - inter)
            share = inter / min(n, pri_size[j])
            if iou > best_iou or (iou == best_iou and share > best_share):
                best_iou, best_share, best_id = iou, share, j
        d = float(dist[m].min()) if dist is not None else float("inf")
        cov = float(covered[m].mean())
        ign = bool((pri_lab[m] == 3).any())
        if unreliable:
            lab, why = "unsure", why_unrel
        elif best_iou >= IOU_MIN or best_share >= SHARE_MIN:
            lab, why = "already there", "overlaps earlier tumour"
        elif cov < 1.0:
            lab, why = "unsure", "not fully covered by the earlier scan"
        elif ign:
            lab, why = "unsure", "touches an earlier ignore region"
        elif d > NEW_MM:
            lab, why = "new", "> %g mm from every earlier tumour" % NEW_MM
        else:
            lab, why = "unsure", "within %g mm of an earlier tumour, no real overlap" % NEW_MM
        code = {"new": 1, "already there": 2, "unsure": 3}[lab]
        out_lab[m] = code
        if code < 3:
            out_ins[m] = int(t.lesion_id)
        if lab == "already there":
            matched.add(best_id)
        rows.append({"pair_id": pr.pair_id, "version": pr.version, "set": pr.set, "split": pr.split, "current_scan": pr.current_scan,
                     "tumour_id": int(t.lesion_id), "label": lab, "reason": why, "inplane_max_diameter_mm": t.inplane_max_diameter_mm,
                     "size_stratum": t.size_stratum, "voxels": n, "best_iou": round(best_iou, 3), "best_share_of_smaller": round(best_share, 3),
                     "distance_mm": round(d, 1) if np.isfinite(d) else "", "covered_share": round(cov, 3), "touches_prior_ignore": ign,
                     "matched_prior_id": best_id if lab == "already there" else "",
                     "volume_ratio": round(n / pri_size[best_id], 3) if lab == "already there" else ""})
    gone = sum(1 for j in pri_size if j not in matched and covered[pri_ins == j].mean() == 1.0
               and not (cur_ins[pri_ins == j] > 0).any())
    os.makedirs(out_maps, exist_ok=True)
    save(out_ins, ref, os.path.join(out_maps, "lesion_instances.nii.gz"))
    save(out_lab, ref, os.path.join(out_maps, "lesion_label.nii.gz"))   # written last: marks the pair as done
    c = pd.Series([r["label"] for r in rows]).value_counts()
    return rows, {"pair_id": pr.pair_id, "version": pr.version, "set": pr.set, "split": pr.split, "unreliable": unreliable,
                  "new": int(c.get("new", 0)), "already_there": int(c.get("already there", 0)), "unsure": int(c.get("unsure", 0)),
                  "earlier_tumours": len(pri_size), "gone": gone,
                  "pair_label": "new" if c.get("new", 0) else ("none" if not c.get("unsure", 0) else "unsure_only")}


def summary(T, P):
    L = ["# EXP-011a step 4: tumour labels (counts only)", "",
         "Rule D4: already there = IoU >= %.1f or overlap >= %d %% of the smaller tumour; new = > %g mm from every aligned "
         "earlier tumour, fully covered by the earlier scan, not touching an earlier ignore region; otherwise unsure "
         "(neutral). Pairs with a flagged or poorly judged alignment: all unsure." % (IOU_MIN, 100 * SHARE_MIN, NEW_MM), "",
         "| Set | Split | Pairs | Pairs with a new tumour | Tumours | New | Already there | Unsure |", "|---|---|---|---|---|---|---|---|"]
    for (s, sp), g in T.groupby(["set", "split"]):
        p = P[(P.set == s) & (P.split == sp)]
        c = g.label.value_counts()
        L.append("| %s | %s | %d | %d | %d | %d | %d | %d |" % (s, sp, len(p), int((p.pair_label == "new").sum()), len(g),
                                                                c.get("new", 0), c.get("already there", 0), c.get("unsure", 0)))
    L += ["", "| Label | < 10 mm | 10-19 | 20-29 | >= 30 |", "|---|---|---|---|---|"]
    for lab, g in T.groupby("label"):
        c = g.size_stratum.value_counts()
        L.append("| %s | %d | %d | %d | %d |" % (lab, c.get("<10", 0), c.get("10-19", 0), c.get("20-29", 0), c.get(">=30", 0)))
    L += ["", "Reasons for unsure: " + ", ".join("%s %d" % kv for kv in T[T.label == "unsure"].reason.value_counts().items()),
          "", "Pairs: new %d, none (only already-there tumours) %d, unsure only %d; earlier tumours gone (no current match): %d" % (
              (P.pair_label == "new").sum(), (P.pair_label == "none").sum(), (P.pair_label == "unsure_only").sum(), P.gone.sum())]
    a = T[T.label == "already there"].volume_ratio.astype(float)
    if len(a):
        L.append("Already-there tumours, volume ratio later / earlier: median %.2f (IQR %.2f-%.2f)" % (a.median(), a.quantile(.25), a.quantile(.75)))
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--out", default=None)
    ap.add_argument("--pairs", default=None, help="another pair list (round 2: all CancerVerse batches); needs its own --out")
    ap.add_argument("--aligned", default=None, help="folder of the alignments (tests)")
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--workers", type=int, default=1, help="pairs labelled at the same time (about 1 GB each)")
    a = ap.parse_args()
    E = os.path.join(a.project, "outputs", "experiments", "EXP-011a")
    out = a.out or os.path.join(E, "labels")
    aligned = a.aligned or os.path.join(E, "aligned")
    if a.pairs and not a.out:
        sys.exit("STOP: --pairs needs its own --out")
    pairs = pd.read_csv(a.pairs or os.path.join(E, "pairs", "pairs.csv"))
    qc = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(aligned, "qc", "*.csv"))], ignore_index=True)
    qc = qc[qc.status == "ok"].drop_duplicates("pair_id").set_index("pair_id")
    stored = pairs[pairs.pair_id.isin(qc.index) & pairs.pair_id.map(
        lambda p: os.path.exists(os.path.join(aligned, p, "prior_instances_on_current.nii.gz")))]
    not_stored = int((~pairs.pair_id.isin(stored.pair_id) & pairs.set.ne("not_used")).sum())
    if a.only:
        stored = stored[stored.pair_id.isin(a.only)]
    calls = review_calls(aligned)
    les = {v: cv_tables.lesions(a.project, v) for v in sorted(set(stored.version))}
    ignored = {"v1": {}, "v2": cv_tables.ignored_outlines(a.project)[0]}   # v1's review was applied before alignment
    os.makedirs(out, exist_ok=True)
    trows, prows, done = [], [], 0
    prs = [pr for _, pr in stored.iterrows()]
    with ProcessPoolExecutor(a.workers) as ex:                      # map keeps the order of the list
        for k, (rows, prow) in enumerate(ex.map(
                label_pair, prs, [qc.loc[p.pair_id] for p in prs], [calls.get(p.pair_id, "") for p in prs],
                [a.project] * len(prs), [aligned] * len(prs), [os.path.join(out, "maps", p.pair_id) for p in prs],
                [les[p.version][les[p.version].case_id == p.current_scan] for p in prs],
                [ignored.get(p.version) for p in prs]), 1):
            trows += rows
            prows.append(prow)
            done += 1
            if k % 25 == 0:
                print("  %d / %d pairs" % (k, len(stored)), flush=True)
    T = pd.DataFrame(trows, columns=TCOLS)
    P = pd.DataFrame(prows)
    if not a.only:
        T.to_csv(os.path.join(out, "tumours.csv"), index=False, lineterminator="\n")
        P.to_csv(os.path.join(out, "pairs.csv"), index=False, lineterminator="\n")
    text = summary(T, P)
    open(os.path.join(out, "summary.md" if not a.only else "summary_only.md"), "w").write(text)
    print(text)
    print("done: %d pairs labelled (pairs of the other sets without stored aligned files, not labelled yet: %d)" % (
        done, not_stored))


if __name__ == "__main__":
    sys.exit(main())
