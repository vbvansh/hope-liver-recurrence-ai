#!/usr/bin/env python3
"""EXP-004 error study (validation only): which lesions do EXP-001 / EXP-002 / EXP-003 miss, and what are their false
alarms, at each model's pass mark (chosen on validation)?

What, per validation lesion (classes 1-2 as scored): found / missed by each model; size (in-plane diameter, native),
dataset, diagnosis, class, share inside the automatic PVP liver (liver_overlap_pvp: edge tumours), phase registration
of its case (lowest liver Dice of NC / AP / DP vs PVP, flagged registration, missing phase), and visibility = mean HU
inside the lesion minus mean HU of the surrounding liver (a 5 mm ring inside the automatic liver, other lesions
removed) on the PVP and AP images. Per false alarm of each model: size (equivalent diameter), share inside the
automatic liver, mean PVP HU (> 150 HU: vessel-like), distance to the nearest true lesion (<= 5 mm: "next to a
lesion"), dataset and diagnosis of the case.
Validation only: the error study may guide the next method, so it must not look at the test set.

Outputs: <out>/lesions.csv and false_alarms.csv (case ids: keep on disk); <results>/error_study.md (counts only).
Usage: python -I error_study.py --root <project> --exps EXP-001 EXP-002 EXP-003 --out <dir> --results <dir>
"""
import argparse
import csv
import json
import os
from collections import defaultdict

import numpy as np
import SimpleITK as sitk
from scipy import ndimage

BALL5 = ndimage.generate_binary_structure(3, 1)


def read(p):
    return sitk.GetArrayFromImage(sitk.ReadImage(p))


def rate(rows, key, models):
    """Miss counts per value of key for each model."""
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    out = []
    for g in sorted(groups, key=str):
        rs = groups[g]
        out.append("| %s | %d | %s | %d |" % (g, len(rs), " | ".join("%d (%.0f %%)" % (sum(not r["found_" + m] for r in rs),
                   100 * sum(not r["found_" + m] for r in rs) / len(rs)) for m in models),
                   sum(all(not r["found_" + m] for m in models) for r in rs)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", required=True)
    ap.add_argument("--exps", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--results", required=True)
    args = ap.parse_args()
    R = os.path.join(args.root, "processed", "v1")
    E = os.path.join(args.root, "outputs", "experiments")
    man = {r["case_id"]: r for r in csv.DictReader(open(os.path.join(R, "manifest.csv")))}
    rel = {(r["case_id"], r["lesion_id"]): r for r in csv.DictReader(open(os.path.join(R, "lesions.csv")))}
    thr = {m: json.load(open(os.path.join(E, m, "pass_marks.json")))["lesion_threshold"] for m in args.exps}
    cases = [l.strip() for l in open(os.path.join(E, args.exps[0], "val_cases.txt")) if l.strip()]
    found = {m: {} for m in args.exps}
    fas = {m: defaultdict(list) for m in args.exps}
    for m in args.exps:
        for r in csv.DictReader(open(os.path.join(E, m, "score_val", "lesions.csv"))):
            s = r["matched_score"]
            found[m][(r["case_id"], r["lesion_id"])] = s not in ("", "None") and float(s) >= thr[m]
        for r in csv.DictReader(open(os.path.join(E, m, "score_val", "candidates.csv"))):
            if r["status"] in ("FP", "FP_duplicate", "unverifiable") and float(r["score"]) >= thr[m]:
                fas[m][r["case_id"]].append(r)
    lrows, frows = [], []
    for cid in cases:
        cd = os.path.join(R, "cases", cid)
        pvp = read(os.path.join(cd, "image_pvp.nii.gz")).astype(np.float32)
        apim = read(os.path.join(cd, "image_ap.nii.gz")).astype(np.float32) if os.path.exists(os.path.join(cd, "image_ap.nii.gz")) else None
        liver = read(os.path.join(cd, "liver_pvp.nii.gz")) > 0
        inst = read(os.path.join(cd, "lesion_instances.nii.gz"))
        lab = read(os.path.join(cd, "lesion_label.nii.gz"))
        any_les = lab > 0
        mc = man[cid]
        dices = [float(mc[k]) for k in ("liver_dice_nc", "liver_dice_ap", "liver_dice_dp") if mc.get(k) not in ("", None)]
        reg = min(dices) if dices else float("nan")
        missing = mc["phases_present"].count("False") if "False" in mc["phases_present"] else 0
        for (c, lid), r in rel.items():
            if c != cid or r["in_release"] != "True" or r["class"] not in ("1", "2"):
                continue
            m = inst == int(lid)
            if not m.any():
                continue
            ring = ndimage.binary_dilation(m, BALL5, iterations=5) & liver & ~any_les
            vis = lambda im: float(im[m].mean() - im[ring].mean()) if (im is not None and ring.any()) else float("nan")
            d = float(r["inplane_max_diameter_mm"])
            row = {"case_id": cid, "lesion_id": lid, "dataset": r["dataset"], "diagnosis": mc["diagnosis"],
                   "class": "malignant" if r["class"] == "1" else "haemangioma", "diameter_mm": d,
                   "size": "< 20 mm" if d < 20 else "20-29 mm" if d < 30 else ">= 30 mm",
                   "liver_overlap_pvp": float(r["liver_overlap_pvp"]) if r["liver_overlap_pvp"] else float("nan"),
                   "registration_min_dice": reg, "registration_flagged": mc["registration_failed"], "missing_phases": missing,
                   "contrast_pvp_hu": round(vis(pvp), 1), "contrast_ap_hu": round(vis(apim), 1)}
            for mm in args.exps:
                row["found_" + mm] = found[mm].get((cid, lid), False)
            lrows.append(row)
        if any(fas[mm][cid] for mm in args.exps):
            dist = ndimage.distance_transform_edt(~(inst > 0)) if (inst > 0).any() else None
            for mm in args.exps:
                if not fas[mm][cid]:
                    continue
                cmap = read(os.path.join(E, mm, "candidates_val", cid + "_candidates.nii.gz"))
                for r in fas[mm][cid]:
                    m = cmap == int(r["candidate"])
                    if not m.any():
                        continue
                    share = float(liver[m].mean())
                    hu = float(pvp[m].mean())
                    near = float(dist[m].min()) if dist is not None else float("inf")
                    kind = ("next to a real lesion (<= 5 mm)" if near <= 5 else "outside the automatic liver (< 50 %)" if share < 0.5
                            else "bright, vessel-like (PVP > 150 HU)" if hu > 150 else "inside the liver, other")
                    frows.append({"model": mm, "case_id": cid, "candidate": r["candidate"], "status": r["status"],
                                  "score": r["score"], "equivalent_diameter_mm": round((6 * m.sum() / np.pi) ** (1 / 3), 1),
                                  "liver_share": round(share, 2), "mean_pvp_hu": round(hu, 1), "distance_to_lesion_mm": round(near, 1),
                                  "kind": kind, "dataset": mc["dataset"], "diagnosis": mc["diagnosis"]})
    os.makedirs(args.out, exist_ok=True)
    os.makedirs(args.results, exist_ok=True)
    for name, rows in (("lesions.csv", lrows), ("false_alarms.csv", frows)):
        with open(os.path.join(args.out, name), "w", newline="") as f:
            if rows:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
    ms = args.exps
    head = "| Group | Lesions | %s | Missed by all |" % " | ".join("Missed by %s" % m for m in ms)
    sep = "|---|---|" + "---|" * (len(ms) + 1)
    for r in lrows:
        r["edge"] = "< 50 % inside the automatic liver" if r["liver_overlap_pvp"] < 0.5 else ">= 50 % inside"
        r["registration"] = ("phase(s) missing" if r["missing_phases"] else "flagged (liver Dice < 0.9)"
                             if r["registration_flagged"] == "True" else "aligned")
        c = abs(r["contrast_pvp_hu"])
        r["visibility_pvp"] = "unknown" if c != c else "low (< 20 HU)" if c < 20 else "medium (20-50 HU)" if c < 50 else "high (>= 50 HU)"
    lines = ["# EXP-004 error study (validation, %d lesions in %d patients; pass marks from validation: %s)" % (
        len(lrows), len(cases), ", ".join("%s %.4g" % (m, thr[m]) for m in ms)), ""]
    for key, title in (("size", "By lesion size"), ("dataset", "By dataset"), ("diagnosis", "By diagnosis"),
                       ("class", "By class"), ("edge", "By position (edge of the liver)"),
                       ("registration", "By phase alignment of the case"), ("visibility_pvp", "By visibility on PVP (|lesion - liver| HU)")):
        lines += ["## " + title, "", head, sep] + rate(lrows, key, ms) + [""]
    small = [r for r in lrows if r["size"] == "< 20 mm"]
    lines += ["## Small lesions (< 20 mm) in detail", ""]
    for key in ("dataset", "class", "visibility_pvp", "registration", "edge"):
        lines += ["### Small lesions by %s" % key, "", head, sep] + rate(small, key, ms) + [""]
    lines += ["", "## False alarms at the pass mark", "", "| Kind | " + " | ".join(ms) + " |", "|---|" + "---|" * len(ms)]
    kinds = sorted({r["kind"] for r in frows})
    for k in kinds:
        lines.append("| %s | %s |" % (k, " | ".join(str(sum(r["kind"] == k and r["model"] == m for r in frows)) for m in ms)))
    lines.append("| total | %s |" % " | ".join(str(sum(r["model"] == m for r in frows)) for m in ms))
    with open(os.path.join(args.results, "error_study.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:3]))
    print("lesions %d, false alarms %d" % (len(lrows), len(frows)))


if __name__ == "__main__":
    main()
