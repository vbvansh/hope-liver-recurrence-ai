#!/usr/bin/env python3
"""CancerVerse v1 (HCC): apply the data lead's outline review (8 Dec 2026) to the standardised scans.

What: outputs/cancerverse/v1_hcc/outline_check/decisions.csv has one row per reviewed class-1 tumour (the 81 outlines
partly / fully outside their crop or > 200 mm in-plane), decision keep or ignore. For every scan with a decision:
  - its standardised files (lesion_label, lesion_instances, case.json) are first copied to <backup>/cases/<cv_id>/
    (never overwritten), and every run starts from those copies, so a rerun gives the same files;
  - lesion_label: the voxels of an 'ignore' tumour 1 -> 3; lesion_instances: its id -> 0 (ignore regions have no
    instance id; the other ids keep their numbers, so instance id = lesion_id in lesions.csv). A tumour fully outside
    the crop has no voxels on the 1 mm grid: only case.json and the tables record it;
  - case.json: "label_changes" (lesion id, from 1, to 3, change "outline review", reason), "lesions" recounted
    (native / on_grid = class-1 tumours after the review, plus ignored_after_review), "review" (date, who, kept and
    ignored lesion ids).
Checks while writing: every voxel of an ignored tumour must be class 1 in the copy, its id must be on the grid exactly
when the standardisation table says on_grid, and kept tumours must stay untouched.

Why: some CancerVerse outlines lie off the liver or cover implausibly large regions; the data lead looked at all 81
pictures (keep 4 giant outlines inside the crop, ignore 77). Same approach as release v1.1 (steps/relabel.py).

Outputs: the changed case files in place, backups in <backup>/cases/, <release>/qc/relabel_log.csv (one row per scan).
Logs: counts only.
Version 2 (14 Dec 2026): --version v2 reads the decisions of every reviewed v2 batch
(outputs/cancerverse/v2_general/outline_check/batch_*/decisions.csv, same columns: cv_id, lesion_id, decision) and the
v2 standardisation tables (qc/lesions_b*_task_*.csv) of processed/cancerverse_v2; backups in
processed/cancerverse_v2_replaced_review/. Version 1 is unchanged (the default).

Usage: python -I v1_relabel.py [--project P] [--release processed/cancerverse_v1] \
           [--backup processed/cancerverse_v1_replaced_2026-12-09] [--decisions <csv>] [--limit N]
       python -I v1_relabel.py --version v2 --review-date 2026-12-DD
"""
import argparse
import csv
import glob
import json
import os
import shutil

import numpy as np
import pandas as pd
import SimpleITK as sitk

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ["lesion_label.nii.gz", "lesion_instances.nii.gz", "case.json"]
REVIEW = {"date": "2026-12-08", "by": "data lead", "what": "outline check: tumours outside their crop or > 200 mm in-plane"}


def write_image(arr, ref, path):
    img = sitk.GetImageFromArray(arr)
    img.CopyInformation(ref)
    part = path[:-7] + ".part%d.nii.gz" % os.getpid()
    sitk.WriteImage(img, part, True)
    os.replace(part, path)


def reason(r):
    where = r["where"] + (", giant outline (> 200 mm)" if str(r["giant"]) == "True" else "")
    return "%s; %.0f %% inside the automatic liver, %.0f mm from it; mean HU: %s" % (
        where, 100 * float(r["liver_share"]), float(r["distance_to_liver_mm"]), r["hu_kind"])


def relabel(cv, dec, les, release, backup):
    """dec: decisions of this scan; les: {lesion_id: standardisation row}. Returns a log row."""
    src, bak = os.path.join(release, "cases", cv), os.path.join(backup, "cases", cv)
    os.makedirs(bak, exist_ok=True)
    for f in FILES:
        if os.path.exists(os.path.join(src, f)) and not os.path.exists(os.path.join(bak, f)):
            shutil.copy2(os.path.join(src, f), os.path.join(bak, f) + ".part")
            os.replace(os.path.join(bak, f) + ".part", os.path.join(bak, f))
    info = json.load(open(os.path.join(bak, "case.json")))
    lab_img = sitk.ReadImage(os.path.join(bak, "lesion_label.nii.gz"))
    lab = sitk.GetArrayFromImage(lab_img)
    inst = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(bak, "lesion_instances.nii.gz")))
    present = set(int(v) for v in np.unique(inst) if v)
    ignore = dec[dec["decision"] == "ignore"]
    keep = dec[dec["decision"] == "keep"]
    changes, voxels, on_grid_ign = [], 0, 0
    for _, r in ignore.iterrows():
        lid = int(r["lesion_id"])
        sel = inst == lid
        n = int(sel.sum())
        if (n > 0) != (str(les[lid]["on_grid"]) == "True"):
            raise RuntimeError("lesion %d: on the grid = %s, standardisation table says %s" % (lid, n > 0, les[lid]["on_grid"]))
        if n and not np.all(lab[sel] == 1):
            raise RuntimeError("lesion %d: voxels not all class 1 in the copy" % lid)
        lab[sel] = 3
        inst[sel] = 0
        voxels += n
        on_grid_ign += n > 0
        changes.append({"lesion_id": lid, "from": 1, "to": 3, "change": "outline review: ignore", "reason": reason(r),
                        "voxels_on_grid": n})
    for _, r in keep.iterrows():
        if (int(r["lesion_id"]) in present) != (str(les[int(r["lesion_id"])]["on_grid"]) == "True"):
            raise RuntimeError("kept lesion %d: grid presence differs from the table" % int(r["lesion_id"]))
    if changes:
        write_image(lab, lab_img, os.path.join(src, "lesion_label.nii.gz"))
        write_image(inst, lab_img, os.path.join(src, "lesion_instances.nii.gz"))
    n0 = info["lesions"]
    info["lesions"] = {"native": n0["native"] - len(changes), "fragments_ignore": n0["fragments_ignore"],
                       "on_grid": n0["on_grid"] - on_grid_ign, "ignored_after_review": len(changes)}
    info["label_changes"] = changes
    info["review"] = {**REVIEW, "kept": sorted(int(v) for v in keep["lesion_id"]),
                      "ignored": sorted(int(v) for v in ignore["lesion_id"])}
    if info["lesions"]["native"] == 0:
        info["label_status"] = "outlined: 1 liver tumour, 3 ignore (fragments, reviewed outlines); no tumour left after the review"
    else:
        info["label_status"] = "outlined: 1 liver tumour, 3 ignore (fragments, reviewed outlines)"
    part = os.path.join(src, "case.json.part%d" % os.getpid())
    with open(part, "w") as f:
        json.dump(info, f, indent=1)
    os.replace(part, os.path.join(src, "case.json"))
    return {"cv_id": cv, "kept": len(keep), "ignored": len(changes), "ignored_on_grid": on_grid_ign,
            "voxels_changed": voxels, "tumours_left": info["lesions"]["native"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--release", default=None, help="default <project>/processed/cancerverse_v1")
    ap.add_argument("--backup", default=None, help="default <project>/processed/cancerverse_v1_replaced_2026-12-09")
    ap.add_argument("--decisions", default=None)
    ap.add_argument("--limit", type=int, default=0, help="test: only the first N scans")
    ap.add_argument("--version", choices=["v1", "v2"], default="v1")
    ap.add_argument("--review-date", default="", help="v2: date of the data lead's picture review (case.json)")
    a = ap.parse_args()
    if a.version == "v1":
        release = a.release or os.path.join(a.project, "processed", "cancerverse_v1")
        backup = a.backup or os.path.join(a.project, "processed", "cancerverse_v1_replaced_2026-12-09")
        dec = pd.read_csv(a.decisions or os.path.join(a.project, "outputs", "cancerverse", "v1_hcc", "outline_check", "decisions.csv"))
        pattern = "lesions_task_*.csv"
    else:
        if a.review_date:
            REVIEW["date"] = a.review_date   # fallback; each batch's decisions.csv carries its own review date
        release = a.release or os.path.join(a.project, "processed", "cancerverse_v2")
        backup = a.backup or os.path.join(a.project, "processed", "cancerverse_v2_replaced_review")
        files = [a.decisions] if a.decisions else sorted(glob.glob(os.path.join(
            a.project, "outputs", "cancerverse", "v2_general", "outline_check", "batch_*", "decisions.csv")))
        if not files:
            raise SystemExit("no v2 decisions.csv found")
        dec = pd.concat([pd.read_csv(f) for f in files])
        pattern = "lesions_b*_task_*.csv"
    if not set(dec["decision"]) <= {"keep", "ignore"} or dec.duplicated(["cv_id", "lesion_id"]).any():
        raise SystemExit("decisions.csv: decisions must be keep / ignore, one row per lesion")
    les = pd.concat([pd.read_csv(f, dtype=str) for f in sorted(glob.glob(os.path.join(release, "qc", pattern)))])
    les = les[les["class"] == "1"]
    scans = sorted(dec["cv_id"].unique())
    if a.limit:
        scans = scans[:a.limit]
    log = []
    for k, cv in enumerate(scans, 1):
        lt = {int(r["lesion_id"]): r for _, r in les[les["cv_id"] == cv].iterrows()}
        missing = set(int(v) for v in dec.loc[dec["cv_id"] == cv, "lesion_id"]) - set(lt)
        if missing:
            raise SystemExit("scan %d: reviewed lesion ids not in the standardisation table" % k)
        if a.version == "v2" and "date" in dec.columns:
            REVIEW["date"] = str(dec.loc[dec["cv_id"] == cv, "date"].iloc[0])
        log.append(relabel(cv, dec[dec["cv_id"] == cv], lt, release, backup))
        print("[%d/%d] kept %d, ignored %d (on the grid %d, %d voxels), tumours left %d" % (
            k, len(scans), log[-1]["kept"], log[-1]["ignored"], log[-1]["ignored_on_grid"], log[-1]["voxels_changed"],
            log[-1]["tumours_left"]), flush=True)
    with open(os.path.join(release, "qc", "relabel_log.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0]))
        w.writeheader()
        w.writerows(log)
    print("RELABEL DONE: %d scans, %d tumours kept, %d ignored (%d on the grid), %d scans with no tumour left" % (
        len(log), sum(r["kept"] for r in log), sum(r["ignored"] for r in log), sum(r["ignored_on_grid"] for r in log),
        sum(r["tumours_left"] == 0 for r in log)))


if __name__ == "__main__":
    main()
