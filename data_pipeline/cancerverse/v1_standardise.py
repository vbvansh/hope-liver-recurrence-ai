#!/usr/bin/env python3
"""CancerVerse version 1 (HCC): standardise every scan like our releases (one folder per CT scan).

What, per scan of outputs/cancerverse/v1_hcc/scans.csv (decisions B1-B6 of 30 Nov 2026, 7 Dec 2026):
  1. CT (Hugging Face file, int16 with a scale factor) and its TotalSegmentator liver mask (jobs/cancerverse_v1_liver.sh,
     same grid). No liver found -> the scan is left out (exclusion row; decision 7 Dec: crop never from a tumour).
  2. Crop = liver box + 20 mm, clipped to the scan, on a 1 x 1 x 1 mm LPS grid (steps/standardise.crop_grid, the
     release function); image linear -> int16 HU clipped to [-200, 200]; masks nearest neighbour.
  3. Outlined scans (liver_lesion mask not empty): 3D components (26-connectivity) on the native grid, measured with
     lib/components.measure(centres=True) (voxel centres, slices across the S-I axis). Components on 1 slice or with
     in-plane maximum diameter < 5 mm = class 3 ignore (B1, fragments); all others = class 1 "liver tumour" (B2: one
     class) with their own instance id. lesion_label (0 / 1 / 3) and lesion_instances (ids of class-1 lesions) are
     written on the 1 mm grid. Scans without an outline (B3) get image + liver only and case.json says "not outlined":
     never use them as tumour-free.
  4. Per lesion: native measurements + whether it reaches the 1 mm grid (on_grid) and the share of its voxels inside
     the crop box (in_crop_share); never widened (crop never from a lesion mask).
Outputs: <out>/cases/<cv_id>/{image.nii.gz, liver.nii.gz, [lesion_label.nii.gz, lesion_instances.nii.gz], case.json}
(case.json last, so a finished scan is skipped on rerun) and <out>/qc/{scans,lesions}_task_<k>.csv. No healthy-liver
masks (B6). Logs: counts only.

Version 2 (14 Dec 2026): --version v2 --batch B standardises the scans of CancerVerse v2 (all other liver-outline
patients; list outputs/cancerverse/v2_general/scans.csv) that belong to download batch B
(outputs/cancerverse/subsets/v2_batch_B.csv) into processed/cancerverse_v2/ with the same rules; the qc tables are
named scans_b<B>_task_<k>.csv / lesions_b<B>_task_<k>.csv. Version 1 is unchanged (the default).

Usage: python -I v1_standardise.py --task K [--per-task 25] [--out processed/cancerverse_v1] [--only cv_id ...]
       python -I v1_standardise.py --version v2 --batch B --task K
"""
import argparse
import csv
import json
import os
import sys
import time

import nibabel as nib
import numpy as np
import SimpleITK as sitk

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "steps"))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import components as C  # noqa: E402
import standardise as ST  # noqa: E402  (crop_grid, to_hu, resample, on_grid_of, repo_commit, constants)

FRAG_SLICES, FRAG_MM = 1, 5.0
# version -> (list folder under outputs/cancerverse, release folder under processed, release name in case.json)
VERSIONS = {"v1": ("v1_hcc", "cancerverse_v1", "cancerverse_v1 (HCC)"),
            "v2": ("v2_general", "cancerverse_v2", "cancerverse_v2 (general: all other liver-outline patients)")}
SCAN_FIELDS = ["cv_id", "patient", "split", "date", "day", "phase", "outlined", "status", "native_shape", "native_spacing_mm",
               "orientation", "grid_size", "liver_ml_grid", "lesions_native", "fragments_native", "lesions_on_grid",
               "lesions_not_on_grid", "seconds"]
LES_FIELDS = ["cv_id", "patient", "split", "lesion_id", "component", "class", "reason", "voxels", "volume_ml", "slices",
              "inplane_max_diameter_mm", "max3d_diameter_mm", "equivalent_diameter_mm", "size_stratum", "on_grid",
              "in_crop_share"]


def stratum(d):
    return "<10" if d < 10 else "10-19" if d < 20 else "20-29" if d < 30 else ">=30"


def save(img, path):
    part = path[:-7] + ".part%d.nii.gz" % os.getpid()
    sitk.WriteImage(img, part, True)
    os.replace(part, path)


def lesions_native(mask_path):
    """Components of the liver_lesion mask on the native grid: (instances array in nibabel order, rows)."""
    m = nib.load(mask_path)
    arr = np.asarray(m.dataobj) > 0
    spacing = np.asarray(m.header.get_zooms()[:3], float)
    codes = nib.aff2axcodes(m.affine)
    slice_axis = next((i for i, c in enumerate(codes) if c in ("S", "I")), 2)
    labels, _ = C.ndimage.label(arr, structure=C.FULL)
    inst = np.zeros(arr.shape, np.uint16)
    lab = np.zeros(arr.shape, np.uint8)
    rows, k = [], 0
    for comp, box in enumerate(C.ndimage.find_objects(labels), 1):
        idx = np.argwhere(labels[box] == comp) + [s.start for s in box]
        meas = C.measure(idx, spacing, slice_axis, centres=True)
        frag = meas["slices"] <= FRAG_SLICES or meas["inplane_max_diameter_mm"] < FRAG_MM
        sel = tuple(idx.T)
        if frag:
            lab[sel] = 3
            lid, reason = "", "fragment (1 slice or < 5 mm in-plane)"
        else:
            k += 1
            lab[sel], inst[sel] = 1, k
            lid, reason = k, ""
        rows.append({"component": comp, "lesion_id": lid, "class": 3 if frag else 1, "reason": reason, "idx": idx,
                     **meas})
    return lab, inst, rows, m.affine


def in_crop_share(idx, affine, box):
    """Share of voxels (nibabel indices) whose centres lie inside the crop box (LPS mm, [lo, hi])."""
    ras = nib.affines.apply_affine(affine, idx)
    lps = ras * np.array([-1, -1, 1])
    lo, hi = np.array(box[0]) - 0.5, np.array(box[1]) + 0.5
    return float(np.all((lps >= lo) & (lps <= hi), axis=1).mean())


def one(scan, project, out, commit, release_name=VERSIONS["v1"][2]):
    t0 = time.time()
    cv = scan["cv_id"]
    d = os.path.join(out, "cases", cv)
    base = {k: scan[k] for k in ("cv_id", "patient", "split", "date", "day", "phase")}
    base["outlined"] = scan["outlined"] == "True"
    ct_path = os.path.join(project, "data", "CancerVerse", "ct", cv, "ct.nii.gz")
    liver_path = os.path.join(project, "outputs", "liver_masks", "CancerVerse", cv, "liver_ct.nii.gz")
    ct = sitk.ReadImage(ct_path, sitk.sitkFloat32)
    liver = ST.on_grid_of(sitk.ReadImage(liver_path, sitk.sitkUInt8), ct)
    hdr = nib.load(ct_path).header
    row = {**base, "native_shape": "x".join(str(v) for v in hdr.get_data_shape()[:3]),
           "native_spacing_mm": "x".join("%.3f" % v for v in hdr.get_zooms()[:3]),
           "orientation": "".join(nib.aff2axcodes(nib.load(ct_path).affine))}
    if not np.any(sitk.GetArrayViewFromImage(liver)):
        return {**row, "status": "excluded: no liver found by TotalSegmentator (crop impossible)",
                "seconds": round(time.time() - t0, 1)}, []
    ref, box = ST.crop_grid(ct, liver)
    os.makedirs(d, exist_ok=True)
    img = ST.to_hu(ST.resample(ct, ref, default=-1000.0))
    save(img, os.path.join(d, "image.nii.gz"))
    liv = ST.resample(liver, ref, nearest=True)
    save(liv, os.path.join(d, "liver.nii.gz"))
    liver_ml = float(np.count_nonzero(sitk.GetArrayViewFromImage(liv))) / 1000.0
    les_rows, n_les, n_frag, on_grid = [], 0, 0, 0
    if base["outlined"]:
        lab, inst, comps, aff = lesions_native(os.path.join(project, "data", "CancerVerse", "ct", cv, "segmentations",
                                                            "liver_lesion.nii.gz"))
        to_img = lambda a: ST.on_grid_of(sitk.GetImageFromArray(np.ascontiguousarray(np.transpose(a, (2, 1, 0)))), ct)
        lab_g = ST.resample(to_img(lab), ref, nearest=True)
        inst_g = ST.resample(to_img(inst), ref, nearest=True)
        save(lab_g, os.path.join(d, "lesion_label.nii.gz"))
        save(inst_g, os.path.join(d, "lesion_instances.nii.gz"))
        present = set(int(v) for v in np.unique(sitk.GetArrayViewFromImage(inst_g)) if v)
        for c in comps:
            share = in_crop_share(c.pop("idx"), aff, box)
            if c["class"] == 1:
                n_les += 1
                on_grid += c["lesion_id"] in present
            else:
                n_frag += 1
            les_rows.append({**{k: base[k] for k in ("cv_id", "patient", "split")}, **{k: c[k] for k in LES_FIELDS if k in c},
                             "volume_ml": round(c["volume_mm3"] / 1000.0, 3), "size_stratum": stratum(c["inplane_max_diameter_mm"]),
                             "on_grid": (c["lesion_id"] in present) if c["class"] == 1 else "", "in_crop_share": round(share, 3)})
    info = {**base, "dataset": "CancerVerse", "release": release_name, "licence": "CC BY-NC-ND 4.0 (research only, no redistribution)",
            "label_status": ("outlined: 1 liver tumour, 3 ignore (fragments)" if base["outlined"]
                             else "not outlined: no lesion files; unknown, never tumour-free"),
            "native": {"shape": row["native_shape"], "spacing_mm": row["native_spacing_mm"], "orientation": row["orientation"]},
            "grid": {"size": list(ref.GetSize()), "origin": list(ref.GetOrigin()), "spacing_mm": 1.0, "direction": "identity (LPS)"},
            "crop_box_mm": box, "hu_clip": [ST.HU_MIN, ST.HU_MAX], "liver_ml_grid": round(liver_ml, 1),
            "lesions": {"native": n_les, "fragments_ignore": n_frag, "on_grid": on_grid},
            "pipeline_commit": commit}
    part = os.path.join(d, "case.json.part%d" % os.getpid())
    with open(part, "w") as f:
        json.dump(info, f, indent=1)
    os.replace(part, os.path.join(d, "case.json"))
    return {**row, "status": "ok", "grid_size": "x".join(str(v) for v in ref.GetSize()), "liver_ml_grid": round(liver_ml, 1),
            "lesions_native": n_les, "fragments_native": n_frag, "lesions_on_grid": on_grid,
            "lesions_not_on_grid": n_les - on_grid, "seconds": round(time.time() - t0, 1)}, les_rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--version", choices=sorted(VERSIONS), default="v1")
    ap.add_argument("--batch", type=int, default=0, help="v2: download batch (subsets/v2_batch_<B>.csv); required for v2")
    ap.add_argument("--out", default=None, help="default <project>/processed/cancerverse_<version>")
    ap.add_argument("--task", type=int, default=1)
    ap.add_argument("--per-task", type=int, default=25)
    ap.add_argument("--only", nargs="*", help="these cv_ids only (tests)")
    args = ap.parse_args()
    list_dir, rel_dir, rel_name = VERSIONS[args.version]
    out = args.out or os.path.join(args.project, "processed", rel_dir)
    scans = list(csv.DictReader(open(os.path.join(args.project, "outputs", "cancerverse", list_dir, "scans.csv"))))
    if args.version != "v1":
        if args.batch < 1:
            sys.exit("--batch is required for %s" % args.version)
        bfile = os.path.join(args.project, "outputs", "cancerverse", "subsets", "%s_batch_%d.csv" % (args.version, args.batch))
        keep = set(r["cv_id"] for r in csv.DictReader(open(bfile)))
        scans = [s for s in scans if s["cv_id"] in keep]
        if len(scans) != len(keep):
            sys.exit("batch list and scan list disagree: %d vs %d scans" % (len(keep), len(scans)))
    if args.only:
        chunk = [s for s in scans if s["cv_id"] in set(args.only)]
    else:
        chunk = scans[(args.task - 1) * args.per_task: args.task * args.per_task]
    os.makedirs(os.path.join(out, "qc"), exist_ok=True)
    commit = ST.repo_commit()
    srows, lrows, done = [], [], 0
    for k, s in enumerate(chunk, 1):
        cj = os.path.join(out, "cases", s["cv_id"], "case.json")
        if os.path.exists(cj):
            continue
        try:
            r, ls = one(s, args.project, out, commit, rel_name)
        except Exception as e:  # unreadable file etc.: recorded, the task goes on
            r, ls = {k2: s[k2] for k2 in ("cv_id", "patient", "split", "date", "day", "phase", "outlined")}, []
            r["status"] = "failed: %s: %s" % (type(e).__name__, str(e)[:200])
        srows.append(r)
        lrows += ls
        done += 1
        print("[%d/%d] %s, %s: %s, lesions %s, fragments %s, %s s" % (
            k, len(chunk), r.get("phase", ""), "outlined" if s["outlined"] == "True" else "not outlined",
            r["status"].split(":")[0], r.get("lesions_native", "-"), r.get("fragments_native", "-"), r.get("seconds", "-")), flush=True)
    tag = "task_%04d" % args.task if not args.only else "only_%d" % os.getpid()
    if args.version != "v1":
        tag = "b%d_%s" % (args.batch, tag)
    for name, rows, fields in (("scans", srows, SCAN_FIELDS), ("lesions", lrows, LES_FIELDS)):
        p = os.path.join(out, "qc", "%s_%s.csv" % (name, tag))
        with open(p, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            if f.tell() == 0:
                w.writeheader()
            w.writerows(rows)
    print("done: %d scans processed in this run" % done)


if __name__ == "__main__":
    main()
