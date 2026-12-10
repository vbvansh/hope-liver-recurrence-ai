#!/usr/bin/env python3
"""Combine two finished models' candidates: the spots of a "spotter", each spot's confidence mixed with a "judge".

What, per case (EXP-009, 9 Dec 2026): the candidates are exactly the spotter's (its candidate-ID map, linked, never
changed); each candidate's score = (1 - w) x spotter score + w x judge score, where the judge score is the highest
score of the judge's candidates that share at least one voxel with it (0 when the judge has nothing there: "the judge
sees no lesion"). w = --weight (0 = spotter alone, 1 = spotter's spots with the judge's confidence). The patient score
comes from the judge (--patient-from judge, default) or the spotter. Both models must have been converted with
evaluation/candidates_from_nnunet.py on the same release grid (the maps must have the same shape).

Why: EXP-005 (PVP only) finds small lesions as well as EXP-001 (4 phases) but ranks patients worse; this asks whether
letting each model do the job it is good at beats either alone, without training anything.

Outputs (--out): <case>_candidates.nii.gz (symbolic links to the spotter's maps), scores.csv (case_id, candidate_id,
score, score_spotter, score_judge), patient_scores.csv (case_id, score), fuse_settings.json. The shared scorer reads
this folder like any model's candidates.
Usage: python -I evaluation/fuse.py --spotter <candidates dir> --judge <candidates dir> --cases <file> --weight 0.5
           --out <dir> [--patient-from judge|spotter]
"""
import argparse
import csv
import json
import os

import numpy as np
import SimpleITK as sitk


def read_scores(d):
    s = {}
    with open(os.path.join(d, "scores.csv"), newline="") as f:
        for r in csv.DictReader(f):
            if int(r["candidate_id"]) > 0:
                s[(r["case_id"], int(r["candidate_id"]))] = float(r["score"])
    return s


def read_patient(d):
    with open(os.path.join(d, "patient_scores.csv"), newline="") as f:
        return {r["case_id"]: float(r["score"]) for r in csv.DictReader(f)}


def judge_scores(a, b, sb, case):
    """{spotter id: highest judge score over judge candidates sharing a voxel with it (0 if none)}."""
    out = {int(i): 0.0 for i in np.unique(a) if i}
    m = (a > 0) & (b > 0)
    if m.any():
        pairs = np.unique(a[m].astype(np.int64) * 65536 + b[m].astype(np.int64))
        for p in pairs:
            ia, ib = int(p // 65536), int(p % 65536)
            out[ia] = max(out[ia], sb.get((case, ib), 0.0))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--spotter", required=True)
    ap.add_argument("--judge", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--weight", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--patient-from", choices=["judge", "spotter"], default="judge")
    a = ap.parse_args()
    if not 0 <= a.weight <= 1:
        raise SystemExit("--weight must be between 0 and 1")
    cases = [l.strip() for l in open(a.cases) if l.strip()]
    sa, sb = read_scores(a.spotter), read_scores(a.judge)
    pa, pb = read_patient(a.spotter), read_patient(a.judge)
    os.makedirs(a.out, exist_ok=True)
    rows, n_overlap, n_cand = [], 0, 0
    for c in cases:
        fa = os.path.join(a.spotter, c + "_candidates.nii.gz")
        A = sitk.GetArrayFromImage(sitk.ReadImage(fa))
        B = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(a.judge, c + "_candidates.nii.gz")))
        if A.shape != B.shape:
            raise SystemExit("candidate maps differ in shape for a case")
        js = judge_scores(A, B, sb, c)
        for i in sorted(js):
            s_sp = sa[(c, i)]
            rows.append([c, i, "%.6f" % ((1 - a.weight) * s_sp + a.weight * js[i]), "%.6f" % s_sp, "%.6f" % js[i]])
            n_cand += 1
            n_overlap += js[i] > 0
        if not js:
            rows.append([c, 0, "0", "0", "0"])
        link = os.path.join(a.out, c + "_candidates.nii.gz")
        if os.path.lexists(link):
            os.remove(link)
        os.symlink(os.path.abspath(fa), link)
    with open(os.path.join(a.out, "scores.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case_id", "candidate_id", "score", "score_spotter", "score_judge"])
        w.writerows(rows)
    pat = pb if a.patient_from == "judge" else pa
    with open(os.path.join(a.out, "patient_scores.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case_id", "score"])
        w.writerows([c, "%.6f" % pat[c]] for c in cases)
    json.dump({"spotter": os.path.basename(os.path.dirname(os.path.abspath(a.spotter))),
               "judge": os.path.basename(os.path.dirname(os.path.abspath(a.judge))), "weight": a.weight,
               "patient_from": a.patient_from, "cases": len(cases), "candidates": n_cand,
               "candidates_seen_by_judge": n_overlap}, open(os.path.join(a.out, "fuse_settings.json"), "w"), indent=1)
    print("fused %d cases: %d spotter candidates, %d also seen by the judge, weight %.2f, patient score from the %s" % (
        len(cases), n_cand, n_overlap, a.weight, a.patient_from))


if __name__ == "__main__":
    main()
