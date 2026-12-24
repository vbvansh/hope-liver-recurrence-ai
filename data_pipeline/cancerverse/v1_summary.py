#!/usr/bin/env python3
"""CancerVerse v1 (HCC) and v2 (all other liver-outline patients): final tables, checks, check pictures and README.

What (after v1_standardise.py and v1_relabel.py):
  1. Tables: manifest.csv (one row per CT scan of the v1 list, the excluded one included), lesions.csv (one row per
     tumour appearance = class-1 component of the standardisation, with the outline-review change; columns the shared
     scorer reads: case_id, lesion_id, class, in_release, inplane_max_diameter_mm), patients.csv, exclusion.csv
     (the excluded scan + flagged-and-kept scans), splits/ (the patient split of v1_list.py; patient and scan lists).
  2. Checks. Per scan (every scan, or --limit N random ones + every reviewed scan for tests): files, one 1 mm LPS
     identity grid, pixel types, values, labels vs instances vs lesions.csv, crop recomputed from the native liver mask
     (crop never from a tumour), case.json vs tables, review applied exactly (against the backup copies). Whole set:
     split by patient and reproducible (same seed), every split has each phase / size stratum / recurrence-like
     patients, tumour counts = the v1 list, fragment rule, all 81 review decisions applied, no private paths.
     -> qc/checks.md (PASS / FAIL per check), qc/check_details.csv (failures, with ids: disk only).
  3. qc/summary.md (counts only), qc/pictures/check_NN.png + index.csv (ids on disk only): random outlined scans per
     phase, not-outlined scans, the kept giant outlines and outlines set to ignore (yellow), for the data lead.
  4. README.md (numbers filled from the tables).

Why: the end product of CancerVerse v1 (STANDARD.md "CancerVerse v1"; docs/notes/2026-12-07_cancerverse_v1_end_product
_and_next_experiments.md); its checks must pass before the raw downloads are deleted (decision B4).

Version 2 (23 Dec 2026): --version v2 does the same for processed/cancerverse_v2, built in 5 download batches: tables
qc/{scans,lesions}_b<B>_task_*.csv (a scan processed twice: its last ok row counts), decisions.csv of every batch (picture
names b<B>_<number>), backups processed/cancerverse_v2_replaced_review, columns batch and diagnosis (from the ICD-10
group), scans that failed excluded with the reason in outputs/cancerverse/v2_general/unusable_scans.csv, and a check that no patient is also in v1. --batches 1 2 3
restricts it to finished batches (tests). Since 22 Dec 2026 an empty CancerVerse outline means "no liver tumour found by
the CancerVerse radiologists" (authors' answer, data lead's decision); the flag "outlined = False" is unchanged.

Usage: python -I v1_summary.py [--version v2 [--batches B ...]] [--project P] [--release R] [--backup B] [--workers 4] [--limit N] [--no-pictures]
Prints counts only; exits with status 1 and "CHECKS FAILED" when a check fails.
"""
import argparse
import csv
import getpass
import glob
import json
import os
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import SimpleITK as sitk
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "steps"))
import standardise as ST  # noqa: E402  (crop_grid, HU range)
import v1_list  # noqa: E402  (split_patients: same seed and rule as the list)

STRATA = ["<10", "10-19", "20-29", ">=30"]
SPLITS = ["train", "val", "test"]
MAIN_PHASES = ["portal_venous", "arterial_late", "arterial_early", "non-contrast"]
SMALL_LIVER_ML = 500.0
TYPES = {"image.nii.gz": "16-bit signed integer", "liver.nii.gz": "8-bit unsigned integer",
         "lesion_label.nii.gz": "8-bit unsigned integer", "lesion_instances.nii.gz": "16-bit unsigned integer"}
VER = {
    "v1": {"list": "v1_hcc", "release": "cancerverse_v1", "backup": "cancerverse_v1_replaced_2026-12-09", "title": "CancerVerse v1 (HCC)"},
    "v2": {"list": "v2_general", "release": "cancerverse_v2", "backup": "cancerverse_v2_replaced_review",
           "title": "CancerVerse v2 (liver tumours other than coded HCC)"}}
DIAGNOSIS = {"liver metastases (C78.7)": "liver metastases", "intrahepatic cholangiocarcinoma (C22.1)": "ICC",
             "other primary liver cancer (C22.x)": "other primary liver cancer", "other cancer code only": "other cancer code",
             "non-cancer code only": "non-cancer code", "no ICD-10 code": "no code"}
NO_OUTLINE = "not outlined: no liver tumour found by the CancerVerse radiologists"
RED, YELLOW, GREEN, WHITE = (255, 40, 40), (255, 220, 0), (0, 220, 0), (255, 255, 255)


# ---------------------------------------------------------------- tables

def load(project, release, version="v1", batches=None):
    ld = os.path.join(project, "outputs", "cancerverse", VER[version]["list"])
    read = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)  # noqa: E731
    scans, pats = read(os.path.join(ld, "scans.csv")), read(os.path.join(ld, "patients.csv"))
    if version == "v1":
        std = pd.concat([read(f) for f in sorted(glob.glob(os.path.join(release, "qc", "scans_task_*.csv")))])
        les = pd.concat([read(f) for f in sorted(glob.glob(os.path.join(release, "qc", "lesions_task_*.csv")))])
        dec = read(os.path.join(ld, "outline_check", "decisions.csv"))
        dec["picture"] = ["check_%02d" % int(n) for n in dec["number"]]
        return scans, pats, std, les, dec, pats
    def tables(kind):
        out = []
        for f in sorted(glob.glob(os.path.join(release, "qc", kind + "_b*_task_*.csv"))):
            b = re.search(r"_b(\d+)_task", os.path.basename(f)).group(1)
            if not batches or b in batches:
                out.append(read(f).assign(batch=b))
        return pd.concat(out, ignore_index=True)
    std = tables("scans")
    std["_ok"] = std["status"].str.startswith("ok")          # a scan processed twice: the last ok row, else the last row
    std = std.sort_values("_ok", kind="stable").drop_duplicates("cv_id", keep="last").drop(columns="_ok").sort_index()
    # scans that could not be processed at all, with the reason found by looking into each (unusable_scans.csv)
    known = dict(read(os.path.join(ld, "unusable_scans.csv"))[["cv_id", "reason"]].values)
    failed = std["status"].str.startswith("failed")
    unknown = int((~std["cv_id"][failed].isin(known)).sum())
    if unknown:
        raise SystemExit("STOP: %d scans failed in the standardisation without a reason in unusable_scans.csv" % unknown)
    std.loc[failed, "status"] = "excluded: " + std["cv_id"][failed].map(known)
    les = tables("lesions").drop_duplicates(["cv_id", "component"], keep="last")   # fragments have no lesion_id
    dec = []
    for f in sorted(glob.glob(os.path.join(ld, "outline_check", "batch_*", "decisions.csv"))):
        b = re.search(r"batch_(\d+)", f).group(1)
        if not batches or b in batches:
            d = read(f)
            dec.append(d.assign(batch=b, picture=["check_b%s_%03d" % (b, int(n)) for n in d["number"]]))
    dec = pd.concat(dec, ignore_index=True)
    scans["batch"] = scans["cv_id"].map(dict(zip(std["cv_id"], std["batch"]))).fillna("")
    all_pats = pats
    if batches:
        scans = scans[scans["batch"] != ""]
        pats = pats[pats["patient"].isin(set(scans["patient"]))]
    return scans.reset_index(drop=True), pats.reset_index(drop=True), std, les, dec, all_pats


def slice_mm(orientation, spacing):
    try:
        sp = [float(v) for v in spacing.split("x")]
        return sp[next(i for i, c in enumerate(orientation) if c in "SI")]
    except (StopIteration, ValueError, IndexError):
        return float("nan")


def review_reason(r):
    giant = ", giant outline (> 200 mm)" if r["giant"] == "True" else ""
    return "%s%s; %.0f %% inside the automatic liver, %.0f mm from it; mean HU: %s" % (
        r["where"], giant, 100 * float(r["liver_share"]), float(r["distance_to_liver_mm"]), r["hu_kind"])


def build_tables(scans, pats, std, les, dec, version="v1"):
    diag = {} if version == "v1" else dict(zip(pats["patient"], pats["icd_group"].map(DIAGNOSIS)))
    std = std.set_index("cv_id")
    meta = scans.set_index("cv_id")
    t = les[les["class"] == "1"].copy()
    frag = les[les["class"] == "3"]
    d = dec.set_index(["cv_id", "lesion_id"])
    keys = list(zip(t["cv_id"], t["lesion_id"]))
    t["decision"] = [d.loc[k, "decision"] if k in d.index else "" for k in keys]
    t["review_picture"] = [d.loc[k, "picture"] if k in d.index else "" for k in keys]
    t["change_reason"] = [review_reason(d.loc[k]) if k in d.index else "" for k in keys]
    t["class_source"] = "1"
    t["class"] = np.where(t["decision"] == "ignore", "3", "1")
    t["change"] = t["decision"].map({"ignore": "outline review: ignore", "keep": "outline review: keep"}).fillna("")
    t["in_release"] = (t["class"] == "1") & (t["on_grid"] == "True")
    for c in ("date", "day", "phase"):
        t[c] = t["cv_id"].map(meta[c])
    lesions = t.rename(columns={"cv_id": "case_id"})[
        ["case_id", "patient", "split", "date", "day", "phase", "lesion_id", "class_source", "class", "change",
         "change_reason", "review_picture", "voxels", "volume_ml", "slices", "inplane_max_diameter_mm",
         "max3d_diameter_mm", "equivalent_diameter_mm", "size_stratum", "on_grid", "in_crop_share", "in_release"]]
    lesions = lesions.sort_values(["patient", "date", "case_id"], kind="stable")

    counted = t[t["in_release"]]
    n_by = counted.groupby("cv_id").size()
    n_src = t.groupby("cv_id").size()
    n_frag = frag.groupby("cv_id").size()
    n_rev = t[t["decision"] == "ignore"].groupby("cv_id").size()
    strat = counted.groupby(["cv_id", "size_stratum"]).size().unstack(fill_value=0)
    maxd = counted.assign(d=counted["inplane_max_diameter_mm"].astype(float)).groupby("cv_id")["d"].max()
    rows, excl = [], []
    for _, s in scans.iterrows():
        cv = s["cv_id"]
        q = std.loc[cv]
        excluded = not q["status"].startswith("ok")
        outlined = s["outlined"] == "True"
        n = int(n_by.get(cv, 0))
        flags = []
        if not excluded and outlined and int(n_src.get(cv, 0)) == 0:
            flags.append("outlined, only fragments (no tumour >= 5 mm on >= 2 slices)")
        if not excluded and outlined and int(n_src.get(cv, 0)) > 0 and n == 0:
            flags.append("outlined, no tumour left after the outline review")
        if not excluded and float(q["liver_ml_grid"]) < SMALL_LIVER_ML:
            flags.append("liver on the 1 mm grid < 500 ml (likely partial liver coverage)")
        row = {"case_id": cv, "patient": s["patient"], "split": s["split"], "date": s["date"], "day": s["day"],
               "phase": s["phase"] or "not recorded", "outlined": outlined, "status": "excluded" if excluded else "ok",
               "excluded": excluded, "dataset": "CancerVerse", "diagnosis": diag.get(s["patient"], "HCC"), "native_shape": q["native_shape"],
               "native_spacing_mm": q["native_spacing_mm"],
               "native_slice_mm": round(slice_mm(q["orientation"], q["native_spacing_mm"]), 3),
               "orientation": q["orientation"], "grid_size": q["grid_size"], "liver_ml_grid": q["liver_ml_grid"],
               "n_tumours": n if outlined and not excluded else "", "max_diameter_bin": "",
               "n_fragments_ignore": int(n_frag.get(cv, 0)) if outlined and not excluded else "",
               "n_review_ignore": int(n_rev.get(cv, 0)) if outlined and not excluded else "",
               "flags": "; ".join(flags),
               "label_status": ("excluded" if excluded else "outlined" if outlined else NO_OUTLINE)}
        if version != "v1":
            row["batch"] = s["batch"]
        for st in STRATA:
            row["n_" + st] = int(strat.loc[cv, st]) if cv in strat.index and st in strat.columns else (0 if row["n_tumours"] != "" else "")
        if n:
            dd = maxd[cv]
            row["max_diameter_bin"] = "<10" if dd < 10 else "10-19" if dd < 20 else "20-29" if dd < 30 else ">=30"
        elif row["n_tumours"] == 0:
            row["max_diameter_bin"] = "none"
        rows.append(row)
        if excluded:
            excl.append({"case_id": cv, "patient": s["patient"], "split": s["split"], "stage": "standardise",
                         "reason": q["status"].split(": ", 1)[-1], "excluded_from_split": True})
        for fl in flags:
            excl.append({"case_id": cv, "patient": s["patient"], "split": s["split"],
                         "stage": "outline review" if "review" in fl else "check", "reason": fl,
                         "excluded_from_split": False})
    order = ["case_id", "patient", "split", "date", "day", "phase", "outlined", "status", "excluded", "dataset",
             "diagnosis", "native_shape", "native_spacing_mm", "native_slice_mm", "orientation", "grid_size",
             "liver_ml_grid", "n_tumours"] + ["n_" + s for s in STRATA] + [
             "max_diameter_bin", "n_fragments_ignore", "n_review_ignore", "flags", "label_status"] + (["batch"] if version != "v1" else [])
    manifest = pd.DataFrame(rows)[order]
    exclusion = pd.DataFrame(excl, columns=["case_id", "patient", "split", "stage", "reason", "excluded_from_split"])

    m = manifest[~manifest["excluded"]]
    p = pats.copy()
    g = manifest.groupby("patient")
    p["scans"] = p["patient"].map(g.size()).fillna(0).astype(int)
    p["scans_usable"] = p["patient"].map(m.groupby("patient").size()).fillna(0).astype(int)
    p["outlined_scans"] = p["patient"].map(m[m["outlined"]].groupby("patient").size()).fillna(0).astype(int)
    p["tumours_counted"] = p["patient"].map(counted.groupby("patient").size()).fillna(0).astype(int)
    p["phases"] = p["patient"].map(m.groupby("patient")["phase"].apply(
        lambda s: "; ".join("%s %d" % kv for kv in sorted(Counter(s).items()))))
    days = pd.to_numeric(manifest["day"], errors="coerce")
    p["span_days"] = p["patient"].map(days.groupby(manifest["patient"]).max()).fillna(0).astype(int)
    p["recurrence_like"] = p["stratum"].str.endswith("recurrence-like")
    return manifest, lesions, p, exclusion


def write_tables(release, manifest, lesions, patients, exclusion, title=VER["v1"]["title"]):
    def save(df, path):
        part = path + ".part%d" % os.getpid()
        df.to_csv(part, index=False)
        os.replace(part, path)
    save(manifest, os.path.join(release, "manifest.csv"))
    save(lesions, os.path.join(release, "lesions.csv"))
    save(patients, os.path.join(release, "patients.csv"))
    save(exclusion, os.path.join(release, "exclusion.csv"))
    sd = os.path.join(release, "splits")
    os.makedirs(sd, exist_ok=True)
    save(patients[["patient", "split", "stratum", "scan_dates", "course"]], os.path.join(sd, "splits.csv"))
    usable = manifest[~manifest["excluded"]]
    lines = ["# %s split (counts only)" % title, "",
             "Patient-level 70 / 10 / 20, seed 0, strata = follow-up (1 / 2-3 / >= 4 scan dates) x course "
             "(recurrence-like or not); every scan of a patient is in its patient's split.", "",
             "| Split | Patients | Usable scans | Outlined scans | Tumours counted | Recurrence-like patients |",
             "|---|---|---|---|---|---|"]
    for s in SPLITS:
        ps = patients[patients["split"] == s]
        us = usable[usable["split"] == s]
        for name, ids in (("%s_patients.txt" % s, ps["patient"]), ("%s.txt" % s, us["case_id"]),
                          ("%s_outlined.txt" % s, us[us["outlined"]]["case_id"])):
            with open(os.path.join(sd, name), "w") as f:
                f.write("".join(i + "\n" for i in sorted(ids)))
        lines.append("| %s | %d | %d | %d | %d | %d |" % (s, len(ps), len(us), int(us["outlined"].sum()),
                                                          int(lesions[(lesions["split"] == s) & lesions["in_release"]].shape[0]),
                                                          int(ps["recurrence_like"].sum())))
    with open(os.path.join(sd, "split_summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")


def private_words(project):
    """Strings that must not appear in the tables: the project path, the home folder and the user name (read at run
    time, so they never enter the code)."""
    words = {os.path.realpath(project), os.path.expanduser("~"), getpass.getuser()}
    return sorted(w for w in words if w and len(w) > 2)


# ---------------------------------------------------------------- per-scan checks

def _info(path):
    r = sitk.ImageFileReader()
    r.SetFileName(path)
    r.ReadImageInformation()
    return r


def check_scan(job):
    """job: dict with the scan's expected facts. Returns (cv_id, [(check, detail)])."""
    cv, d = job["cv_id"], job["dir"]
    bad = []
    if job["excluded"]:
        if os.path.exists(d):
            bad.append(("P1 files", "excluded scan has a case folder"))
        return cv, bad
    want = {"image.nii.gz", "liver.nii.gz", "case.json"}
    if job["outlined"]:
        want |= {"lesion_label.nii.gz", "lesion_instances.nii.gz"}
    have = set(os.listdir(d)) if os.path.isdir(d) else set()
    if have != want:
        bad.append(("P1 files", "missing %s, extra %s" % (sorted(want - have), sorted(have - want))))
        return cv, bad
    # P2 grid and types
    infos = {f: _info(os.path.join(d, f)) for f in want if f.endswith(".nii.gz")}
    ref = infos["image.nii.gz"]
    for f, r in infos.items():
        if r.GetSize() != ref.GetSize() or not np.allclose(r.GetOrigin(), ref.GetOrigin(), atol=1e-4):
            bad.append(("P2 grid", "%s not on the image grid" % f))
        if not np.allclose(r.GetSpacing(), (1, 1, 1), atol=1e-6) or not np.allclose(r.GetDirection(), np.eye(3).ravel(), atol=1e-6):
            bad.append(("P2 grid", "%s spacing / direction not 1 mm identity" % f))
        if sitk.GetPixelIDValueAsString(r.GetPixelID()) != TYPES[f]:
            bad.append(("P2 grid", "%s pixel type %s" % (f, sitk.GetPixelIDValueAsString(r.GetPixelID()))))
    info = json.load(open(os.path.join(d, "case.json")))
    # P3 values
    img = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(d, "image.nii.gz")))
    if img.min() < ST.HU_MIN or img.max() > ST.HU_MAX:
        bad.append(("P3 values", "image outside [-200, 200]"))
    del img
    liv = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(d, "liver.nii.gz")))
    if not set(np.unique(liv).tolist()) <= {0, 1}:
        bad.append(("P3 values", "liver not 0 / 1"))
    if abs(np.count_nonzero(liv) / 1000.0 - float(info["liver_ml_grid"])) > 0.051:
        bad.append(("P3 values", "liver volume differs from case.json"))
    # P4 labels
    if job["outlined"]:
        lab = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(d, "lesion_label.nii.gz")))
        inst = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(d, "lesion_instances.nii.gz")))
        if not set(np.unique(lab).tolist()) <= {0, 1, 3}:
            bad.append(("P4 labels", "label values %s" % sorted(set(np.unique(lab).tolist()))))
        if not np.array_equal(inst > 0, lab == 1):
            bad.append(("P4 labels", "instances do not match class 1"))
        ids = set(int(v) for v in np.unique(inst) if v)
        if ids != set(job["ids"]):
            bad.append(("P4 labels", "instance ids %d vs lesions.csv %d" % (len(ids), len(job["ids"]))))
        # P7 review exact against the backup copies
        if job["reviewed_on_grid"]:
            bd = job["backup_dir"]
            try:
                lab0 = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(bd, "lesion_label.nii.gz")))
                inst0 = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(bd, "lesion_instances.nii.gz")))
                sel = np.isin(inst0, job["reviewed_on_grid"])
                exp_lab = np.where(sel, 3, lab0)
                exp_inst = np.where(sel, 0, inst0)
                if not (sel.any() and np.array_equal(lab, exp_lab) and np.array_equal(inst, exp_inst)):
                    bad.append(("P7 review", "files differ from backup + review"))
            except RuntimeError:
                bad.append(("P7 review", "backup copy missing"))
    # P5 crop recomputed from the native liver mask (header of the raw CT while it exists)
    nl = sitk.ReadImage(job["native_liver"], sitk.sitkUInt8)
    if os.path.exists(job["native_ct"]):
        r = _info(job["native_ct"])
        if tuple(r.GetSize()) == tuple(nl.GetSize()):
            nl.SetOrigin(r.GetOrigin())
            nl.SetSpacing(r.GetSpacing())
            nl.SetDirection(r.GetDirection())
    g, box = ST.crop_grid(nl, nl)
    if not np.allclose(np.array(box), np.array(info["crop_box_mm"]), atol=0.01):
        bad.append(("P5 crop", "crop box differs from the liver box + 20 mm"))
    elif tuple(g.GetSize()) != tuple(ref.GetSize()) or not np.allclose(g.GetOrigin(), ref.GetOrigin(), atol=1e-3):
        bad.append(("P5 crop", "grid differs from the recomputed crop"))
    # P6 case.json
    for k in ("patient", "split", "phase"):
        if str(info.get(k, "")) != job[k]:
            bad.append(("P6 case.json", "%s differs from the list" % k))
    if bool(info.get("outlined")) != job["outlined"]:
        bad.append(("P6 case.json", "outlined flag differs"))
    if job["outlined"]:
        if info["lesions"]["native"] != job["n_native"] or info["lesions"]["on_grid"] != len(job["ids"]):
            bad.append(("P6 case.json", "lesion counts differ from lesions.csv"))
        if job["reviewed"] and "review" not in info:
            bad.append(("P6 case.json", "review not recorded"))
    return cv, bad


# ---------------------------------------------------------------- pictures

def _outline(m):
    return m & ~ndimage.binary_erosion(m)


def _panel(img2d, layers):
    g = ((np.clip(img2d, -200, 200) + 200) / 400.0 * 255).astype(np.uint8)
    rgb = np.stack([g] * 3, axis=-1)
    for m, col in layers:
        rgb[_outline(m)] = col
    im = Image.fromarray(rgb)
    return im.resize((im.size[0] * 2, im.size[1] * 2), Image.NEAREST)


def picture(d, focus_ids, caption, path, backup_dir=None):
    """Axial (left; LPS arrays shown as stored = radiological view) and coronal (right, head at the top) slice through
    the focus (instance ids in the backup copy when given, else the largest class-1 / class-3 region, else the liver)."""
    img = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(d, "image.nii.gz")))
    liv = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(d, "liver.nii.gz"))) > 0
    lab = np.zeros(img.shape, np.uint8)
    if os.path.exists(os.path.join(d, "lesion_label.nii.gz")):
        lab = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(d, "lesion_label.nii.gz")))
    if focus_ids and backup_dir:
        f = np.isin(sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(backup_dir, "lesion_instances.nii.gz"))), focus_ids)
    elif (lab == 1).any():
        f = lab == 1
    elif (lab == 3).any():
        f = lab == 3
    else:
        f = liv
    z, y = int(f.sum(axis=(1, 2)).argmax()), int(f.sum(axis=(0, 2)).argmax())
    ax = _panel(img[z], [(liv[z], GREEN), (lab[z] == 3, YELLOW), (lab[z] == 1, RED)])
    co = _panel(img[::-1, y, :], [(liv[::-1, y, :], GREEN), (lab[::-1, y, :] == 3, YELLOW), (lab[::-1, y, :] == 1, RED)])
    W, H = ax.size[0] + 10 + co.size[0], max(ax.size[1], co.size[1]) + 30
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    canvas.paste(ax, (0, 30))
    canvas.paste(co, (ax.size[0] + 10, 30))
    ImageDraw.Draw(canvas).text((5, 8), caption, fill=WHITE)
    canvas.save(path)


def pictures(release, backup, manifest, lesions, dec, seed=0, max_keep=0):
    out = os.path.join(release, "qc", "pictures")
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, "check_*.png")):
        os.remove(f)
    rng = np.random.default_rng(seed)
    u = manifest[~manifest["excluded"]]
    picks = []
    for ph in MAIN_PHASES:
        pool = sorted(u[(u["phase"] == ph) & ~u["n_tumours"].astype(str).isin(["", "0"])]["case_id"])
        picks += [(c, "random outlined scan", []) for c in rng.choice(pool, min(3, len(pool)), replace=False)]
    pool = sorted(u[~u["outlined"]]["case_id"])
    picks += [(c, "random scan without outline", []) for c in rng.choice(pool, min(2, len(pool)), replace=False)]
    keep = dec[dec["decision"] == "keep"]
    kept = sorted(keep["cv_id"].unique())
    if max_keep and len(kept) > max_keep:
        kept = sorted(rng.choice(kept, max_keep, replace=False))
    picks += [(c, "review: giant outline kept (red)", []) for c in kept]
    ig = lesions[(lesions["change"] == "outline review: ignore") & (lesions["on_grid"] == "True")]
    pool = sorted(ig["case_id"].unique())
    for c in rng.choice(pool, min(4, len(pool)), replace=False):
        ids = [int(v) for v in ig[ig["case_id"] == c]["lesion_id"]]
        picks.append((c, "review: outline set to ignore (yellow)", ids))
    idx = []
    for n, (cv, group, ids) in enumerate(picks, 1):
        r = manifest.set_index("case_id").loc[cv]
        cl = lesions[(lesions["case_id"] == cv) & lesions["in_release"]]
        big = cl["inplane_max_diameter_mm"].astype(float).max() if len(cl) else float("nan")
        cap = "#%02d | %s | %s | %s | tumours %s%s | liver %.0f ml" % (
            n, group, r["phase"], "outlined" if r["outlined"] else "not outlined", len(cl) if r["outlined"] else "-",
            " (largest %.0f mm)" % big if len(cl) else "", float(r["liver_ml_grid"]))
        picture(os.path.join(release, "cases", cv), ids, cap, os.path.join(out, "check_%02d.png" % n),
                os.path.join(backup, "cases", cv) if ids else None)
        idx.append({"number": n, "case_id": cv, "patient": r["patient"], "group": group})
    pd.DataFrame(idx).to_csv(os.path.join(out, "index.csv"), index=False)
    return len(idx)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--version", choices=sorted(VER), default="v1")
    ap.add_argument("--batches", nargs="+", default=None, help="v2: only these download batches (tests before batch 5)")
    ap.add_argument("--release", default=None, help="default <project>/processed/cancerverse_<version>")
    ap.add_argument("--backup", default=None, help="default: the version's folder of files before the outline review")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0, help="test: per-scan checks on N random scans + every reviewed scan (v2: N of them)")
    ap.add_argument("--no-pictures", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    P = a.project
    V = VER[a.version]
    release = a.release or os.path.join(P, "processed", V["release"])
    backup = a.backup or os.path.join(P, "processed", V["backup"])
    scans, pats, std, les, dec, all_pats = load(P, release, a.version, a.batches)
    manifest, lesions, patients, exclusion = build_tables(scans, pats, std, les, dec, a.version)
    write_tables(release, manifest, lesions, patients, exclusion, V["title"])
    print("tables: %d scans (%d excluded), %d tumour rows (%d counted), %d patients, %d exclusion rows" % (
        len(manifest), int(manifest["excluded"].sum()), len(lesions), int(lesions["in_release"].sum()), len(patients),
        len(exclusion)), flush=True)

    results = {}  # check -> list of (case or "", detail)

    def record(name, ok, detail="", case=""):
        results.setdefault(name, [])
        if not ok:
            results[name].append((case, detail))

    # whole-set checks
    sp = scans.groupby("patient")["split"].nunique()
    record("G1 split by patient", bool((sp == 1).all()) and set(scans["patient"]) == set(pats["patient"]),
           "%d patients with scans in more than one split" % int((sp > 1).sum()))
    pmap = dict(zip(pats["patient"], pats["split"]))
    record("G1 split by patient", bool((scans["patient"].map(pmap) == scans["split"]).all()), "scan split != patient split")
    sets = [set(open(os.path.join(release, "splits", "%s_patients.txt" % s)).read().split()) for s in SPLITS]
    record("G1 split by patient", not (sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2]), "patient lists overlap")
    amap = dict(zip(all_pats["patient"], all_pats["split"]))
    again = v1_list.split_patients(dict(zip(all_pats["patient"], all_pats["stratum"])))
    record("G2 split reproducible (seed 0)", again == amap, "%d patients differ" % sum(again.get(p) != s for p, s in amap.items()))
    if a.version != "v1":
        other = set(pd.read_csv(os.path.join(P, "outputs", "cancerverse", VER["v1"]["list"], "patients.csv"), dtype=str)["patient"])
        record("G8 no patient shared with v1", not other & set(pats["patient"]), "%d shared patients" % len(other & set(pats["patient"])))
    u = manifest[~manifest["excluded"]]
    for s in SPLITS:
        ph = set(u[(u["split"] == s) & u["outlined"]]["phase"])
        st = set(lesions[(lesions["split"] == s) & lesions["in_release"]]["size_stratum"])
        rl = int(patients[(patients["split"] == s) & patients["recurrence_like"]].shape[0])
        record("G3 every split has each phase, size stratum, recurrence-like patients",
               set(MAIN_PHASES) <= ph and set(STRATA) <= st and rl > 0, "%s: phases %s, strata %s, recurrence-like %d" % (
                   s, sorted(ph), sorted(st), rl))
    std_ids, list_ids = set(std["cv_id"]), set(scans["cv_id"])
    record("G4 counts = the scan list", std_ids == list_ids and len(std) == len(scans), "standardised scans != list")
    src = les[les["class"] == "1"].groupby("cv_id").size()
    ok_scans = scans[scans["cv_id"].isin(manifest[~manifest["excluded"]]["case_id"])]
    diff = [c for c, n in zip(ok_scans["cv_id"], ok_scans["n_lesions"]) if int(src.get(c, 0)) != int(n)]
    record("G4 counts = the scan list", not diff, "%d scans with another tumour count than the list" % len(diff))
    t1 = les[les["class"] == "1"]
    f3 = les[les["class"] == "3"]
    rule_ok = ((t1["slices"].astype(int) >= 2) & (t1["inplane_max_diameter_mm"].astype(float) >= 5)).all() and \
        ((f3["slices"].astype(int) <= 1) | (f3["inplane_max_diameter_mm"].astype(float) < 5)).all()
    record("G5 sizes native, fragment rule", bool(rule_ok), "a component breaks the fragment rule")
    nf = f3.groupby("cv_id").size()
    diff = [c for c, n, st in zip(std["cv_id"], std["fragments_native"], std["status"]) if st.startswith("ok") and int(nf.get(c, 0)) != int(float(n or 0))]
    record("G4 counts = the scan list", not diff, "%d scans with another fragment count than their standardisation row" % len(diff))
    n_ign = int((lesions["change"] == "outline review: ignore").sum())
    n_keep = int(((lesions["change"] == "outline review: keep") & (lesions["class"] == "1")).sum())
    record("G6 all review decisions applied", n_ign == int((dec["decision"] == "ignore").sum()) and
           n_keep == int((dec["decision"] == "keep").sum()) and not (lesions["class"].eq("3") & lesions["in_release"]).any(),
           "ignored %d, kept %d" % (n_ign, n_keep))
    private = private_words(P)
    priv = []
    for f in ["manifest.csv", "lesions.csv", "patients.csv", "exclusion.csv"]:
        txt = open(os.path.join(release, f)).read()
        priv += [f for w in private if w in txt]
    record("G7 no private paths in tables or case.json", not priv, "%s" % sorted(set(priv)))

    # per-scan checks
    ids = lesions[lesions["in_release"]].groupby("case_id")["lesion_id"].apply(lambda s: sorted(int(v) for v in s)).to_dict()
    native = lesions[lesions["class"] == "1"].groupby("case_id").size().to_dict()   # a tiny tumour can miss the 1 mm grid
    rev = dec.groupby("cv_id")["lesion_id"].apply(list).to_dict()
    ig_grid = lesions[(lesions["change"] == "outline review: ignore") & (lesions["on_grid"] == "True")]
    ig_grid = ig_grid.groupby("case_id")["lesion_id"].apply(lambda s: [int(v) for v in s]).to_dict()
    phase_of = dict(zip(scans["cv_id"], scans["phase"]))
    jobs = []
    for _, r in manifest.iterrows():
        cv = r["case_id"]
        jobs.append({"cv_id": cv, "dir": os.path.join(release, "cases", cv), "excluded": bool(r["excluded"]),
                     "outlined": bool(r["outlined"]), "ids": ids.get(cv, []), "n_native": native.get(cv, 0), "patient": r["patient"], "split": r["split"],
                     "phase": phase_of[cv], "reviewed": cv in rev,
                     "reviewed_on_grid": ig_grid.get(cv, []), "backup_dir": os.path.join(backup, "cases", cv),
                     "native_liver": os.path.join(P, "outputs", "liver_masks", "CancerVerse", cv, "liver_ct.nii.gz"),
                     "native_ct": os.path.join(P, "data", "CancerVerse", "ct", cv, "ct.nii.gz")})
    if a.limit:
        rng = np.random.default_rng(0)
        some = set(rev) if a.version == "v1" else set(rng.choice(sorted(rev), min(a.limit, len(rev)), replace=False))
        pick = set(rng.choice([j["cv_id"] for j in jobs], a.limit, replace=False)) | some | \
            set(manifest[manifest["excluded"]]["case_id"])
        jobs = [j for j in jobs if j["cv_id"] in pick]
    n_checked = 0
    # a worker killed for lack of memory raises BrokenProcessPool here (the job fails instead of waiting forever)
    with ProcessPoolExecutor(a.workers) as pool:
        for cv, bad in pool.map(check_scan, jobs, chunksize=4):
            n_checked += 1
            for name in ("P1 files", "P2 grid", "P3 values", "P4 labels", "P5 crop", "P6 case.json", "P7 review"):
                results.setdefault(name, [])
            for name, detail in bad:
                record(name, False, detail, cv)
            if n_checked % 200 == 0:
                print("checked %d / %d scans" % (n_checked, len(jobs)), flush=True)
    leftovers = glob.glob(os.path.join(release, "cases", "*", "*.part*"))
    record("P1 files", not leftovers, "%d leftover .part files" % len(leftovers))
    case_priv = [j["cv_id"] for j in jobs if not j["excluded"] and any(
        w in open(os.path.join(j["dir"], "case.json")).read() for w in private)]
    record("G7 no private paths in tables or case.json", not case_priv, "%d case.json files" % len(case_priv))

    n_pics = 0 if a.no_pictures else pictures(release, backup, manifest, lesions, dec, max_keep=0 if a.version == "v1" else 6)
    failed = {k: v for k, v in results.items() if v}
    write_reports(release, manifest, lesions, patients, exclusion, dec, results, n_checked, len(manifest), a.limit, n_pics, a.version)
    names = {"P1 files": "every expected file, nothing else", "P2 grid": "one 1 mm LPS identity grid, pixel types",
             "P3 values": "HU in [-200, 200], liver 0 / 1 and its volume", "P4 labels": "labels {0, 1, 3}, instances = class 1 = lesions.csv",
             "P5 crop": "crop = native liver box + 20 mm (never a tumour)", "P6 case.json": "case.json = tables",
             "P7 review": "review applied exactly (vs backup)"}
    for k in sorted(results):
        print("%s %s (%s)" % ("PASS" if not results[k] else "FAIL", k, names.get(k, "whole set")
                              if not results[k] else "%d problems" % len(results[k])))
    print("per-scan checks on %d of %d scans; %d pictures; %.0f s" % (n_checked, len(manifest), n_pics, time.time() - t0))
    if failed:
        print("CHECKS FAILED")
        sys.exit(1)
    print("ALL CHECKS PASSED")


def write_reports(release, manifest, lesions, patients, exclusion, dec, results, n_checked, n_all, limit, n_pics, version="v1"):
    title = VER[version]["title"]
    q = os.path.join(release, "qc")
    with open(os.path.join(q, "check_details.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["check", "case_id", "detail"])
        for k, v in sorted(results.items()):
            for case, detail in v:
                w.writerow([k, case, detail])
    lines = ["# %s: checks" % title, "", "Per-scan checks on %d of %d scans%s." % (
        n_checked, n_all, " (test run: --limit %d)" % limit if limit else ""), "", "| Check | Result | Problems |", "|---|---|---|"]
    for k in sorted(results):
        lines.append("| %s | %s | %d |" % (k, "PASS" if not results[k] else "FAIL", len(results[k])))
    with open(os.path.join(q, "checks.md"), "w") as f:
        f.write("\n".join(lines) + "\n")

    u = manifest[~manifest["excluded"]]
    c = lesions[lesions["in_release"]]
    L = ["# %s: summary (counts only)" % title, "",
         "| Item | All | train | val | test |", "|---|---|---|---|---|"]

    def row(name, f):
        L.append("| %s | %s | %s |" % (name, f(None), " | ".join(str(f(s)) for s in SPLITS)))
    sel = lambda df, s: df if s is None else df[df["split"] == s]  # noqa: E731
    row("Patients", lambda s: len(sel(patients, s)))
    row("Patients with >= 2 scan dates", lambda s: int((sel(patients, s)["scan_dates"].astype(int) >= 2).sum()))
    row("Recurrence-like patients", lambda s: int(sel(patients, s)["recurrence_like"].sum()))
    row("CT scans listed", lambda s: len(sel(manifest, s)))
    row("Usable scans", lambda s: len(sel(u, s)))
    row("Outlined / not outlined", lambda s: "%d / %d" % (int(sel(u, s)["outlined"].sum()), int((~sel(u, s)["outlined"]).sum())))
    row("Tumour appearances counted (class 1)", lambda s: len(sel(c, s)))
    for st in STRATA:
        row("&nbsp;&nbsp;%s mm" % st, lambda s, st=st: int((sel(c, s)["size_stratum"] == st).sum()))
    row("Outlines set to ignore by the review", lambda s: int((sel(lesions, s)["change"] == "outline review: ignore").sum()))
    row("Fragments (ignore regions)", lambda s: int(pd.to_numeric(sel(u, s)["n_fragments_ignore"], errors="coerce").fillna(0).sum()))
    L += ["", "Phases of usable scans: " + ", ".join("%s %d" % kv for kv in Counter(u["phase"]).most_common()) + ".", "",
          "Liver on the 1 mm grid (ml): median %.0f, 5th percentile %.0f, minimum %.0f; < 500 ml: %d scans." % (
              u["liver_ml_grid"].astype(float).median(), u["liver_ml_grid"].astype(float).quantile(0.05),
              u["liver_ml_grid"].astype(float).min(), int((u["liver_ml_grid"].astype(float) < SMALL_LIVER_ML).sum())), "",
          "Native slice thickness (mm): median %.2f; <= 1.5 mm: %.0f %% of usable scans." % (
              u["native_slice_mm"].astype(float).median(), 100 * (u["native_slice_mm"].astype(float) <= 1.5).mean()), "",
          "| exclusion.csv | Rows |", "|---|---|"]
    L += ["| %s (%s) | %d |" % (r, "excluded" if e else "flagged, kept", n)
          for (r, e), n in Counter(zip(exclusion["reason"], exclusion["excluded_from_split"])).most_common()]
    L += ["", "Outline review (%s): %d outlines, %d kept, %d set to ignore (%d of them reach the 1 mm grid)." % (
        " / ".join(sorted(set(dec["date"]))) if "date" in dec and version != "v1" else "8 Dec 2026", len(dec), int((dec["decision"] == "keep").sum()), int((dec["decision"] == "ignore").sum()),
        int(((lesions["change"] == "outline review: ignore") & (lesions["on_grid"] == "True")).sum())), "",
          "Check pictures: %d in qc/pictures/ (green liver, red tumour, yellow ignore)." % n_pics, "", "## Checks", ""]
    L += lines[4:]
    with open(os.path.join(q, "summary.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    write_readme(release, manifest, lesions, patients, exclusion, dec, lines[4:], n_checked, n_all, version)


def write_readme(release, manifest, lesions, patients, exclusion, dec, checks, n_checked, n_all, version="v1"):
    v2 = version == "v2"
    u = manifest[~manifest["excluded"]]
    c = lesions[lesions["in_release"]]
    sp = lambda df: " / ".join(str(int((df["split"] == s).sum())) for s in SPLITS)  # noqa: E731
    strata = ", ".join("%s mm %d" % (st, int((c["size_stratum"] == st).sum())) for st in STRATA)
    size_gb = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(os.path.join(release, "cases")) for f in fs) / 1e9
    flags = Counter(exclusion[~exclusion["excluded_from_split"].astype(bool)]["reason"])
    n_ign = int((dec["decision"] == "ignore").sum())
    excl = Counter(exclusion[exclusion["excluded_from_split"].astype(bool)]["reason"])
    who = ("liver tumours other than coded HCC: mostly metastases; ICC and patients without a diagnosis code included; an outline on at "
           "least one scan" if v2 else "HCC: ICD-10 C22.0, a liver tumour outline on at least one scan")
    diagnoses = "" if not v2 else "\n| Patients by diagnosis code | %s |" % ", ".join(
        "%s %d" % kv for kv in Counter(patients["icd_group"].map(DIAGNOSIS)).most_common())
    scope = ("Every liver-outline patient who is not in version 1 (disjoint patients)", "two disjoint versions avoid any overlap (30 Nov 2026)") if v2 \
        else ("HCC patients only (version 1; version 2 = all other liver-outline patients)", "HOPE's focus is HCC; two disjoint versions avoid any overlap (30 Nov 2026)")
    left = "; ".join("%s: %d" % kv for kv in excl.most_common())
    nk = int((dec["decision"] == "keep").sum())
    n_rule = int(dec["reviewed_by"].str.startswith("rule").sum())
    review = ("Outline review (15-23 Dec 2026 and later batches, data lead, one picture per outline; from batch 4 on, outlines fully outside the "
              "crop are ignored by rule: %d)" % n_rule) if v2 else "Outline review (8 Dec 2026, data lead, %d pictures)" % len(dec)
    text = f"""# {VER[version]["title"]}: standardised scans for HOPE

Built {time.strftime('%d %b %Y')} on the UCL cluster by the HOPE data pipeline (`data_pipeline/cancerverse/`).

**Licence: CC BY-NC-ND 4.0: research use only, non-commercial. Sharing: the CancerVerse authors allowed the HOPE data lead to share these processed files with the HOPE team (recorded 11 Dec 2026{', confirmed for version 2 on 22 Dec 2026' if v2 else ''}). Keep them within the team: do not pass them on, do not make them public, do not share models trained on them outside the team without asking, and never commit pictures or tables with ids to a public repository.** Source: CancerVerse (BodyMaps team, Johns Hopkins University), https://huggingface.co/datasets/BodyMaps/CancerVerse; paper (MICCAI 2026): https://papers.miccai.org/miccai-2026/0148-Paper0562.html. Cite the CancerVerse paper in any work that uses it.

## At a glance

| Item | Number |
|---|---|
| Patients ({who}) | {len(patients)} (train / val / test {sp(patients)}) |{diagnoses}
| CT scans | {len(manifest)} listed, **{len(u)} usable** ({int(manifest['excluded'].sum())} excluded: {left}) |
| Usable scans with a tumour outline / without (no liver tumour found) | {int(u['outlined'].sum())} / {int((~u['outlined']).sum())} |
| Phases (one CT series per visit) | {', '.join('%s %d' % kv for kv in Counter(u['phase']).most_common())} |
| Patients with >= 2 scan dates / recurrence-like course (tumour, none, tumour) | {int((patients['scan_dates'].astype(int) >= 2).sum())} / {int(patients['recurrence_like'].sum())} |
| Tumour appearances counted (class 1; a tumour seen on 3 dates counts 3 times) | **{len(c)}**: {strata}; train / val / test {sp(c)} |
| Ignore regions (class 3) | fragments {int(pd.to_numeric(u['n_fragments_ignore'], errors='coerce').fillna(0).sum())}; outlines set to ignore after the review {n_ign} |
| Size of `cases/` | {size_gb:.1f} GB |

## Layout

```
{VER[version]['release']}/
├── cases/<scan id>/          one folder per CT scan (the CancerVerse ID)
│   ├── image.nii.gz          CT: LPS, 1 x 1 x 1 mm (linear), int16 HU clipped to [-200, 200], crop = automatic liver box + 20 mm
│   ├── liver.nii.gz          TotalSegmentator liver (0 / 1, nearest)
│   ├── lesion_label.nii.gz   outlined scans only: 0 background, 1 liver tumour, 3 ignore
│   ├── lesion_instances.nii.gz  outlined scans only: one id per class-1 tumour (= lesion_id in lesions.csv)
│   └── case.json             patient, split, date, day, phase, native grid, 1 mm grid, crop box, counts, review, commit
├── manifest.csv              one row per scan ({len(manifest)}, the excluded ones included)
├── lesions.csv               one row per tumour appearance ({len(lesions)} rows, {len(c)} counted)
├── patients.csv              one row per patient
├── exclusion.csv             excluded scans + flagged scans (kept)
├── splits/                   splits.csv; <split>_patients.txt, <split>.txt (usable scans), <split>_outlined.txt; split_summary.md
├── qc/                       checks.md, summary.md, check_details.csv, pictures/, relabel_log.csv, build tables (*_task_*.csv)
└── README.md
```

## Tables

- `manifest.csv`: `case_id` (scan), `patient`, `split`, `date`, `day` (days since the patient's first dated scan), `phase`, `outlined`, `status`, `excluded`, `dataset`, `diagnosis` ({'from the ICD-10 codes; not a pathology result' if v2 else 'HCC'}), native shape / spacing / slice thickness / orientation, `grid_size`, `liver_ml_grid`, `n_tumours` and per size stratum, `max_diameter_bin`, `n_fragments_ignore`, `n_review_ignore`, `flags`, `label_status`{', `batch` (download batch)' if v2 else ''}.
- `lesions.csv`: `case_id`, `patient`, `split`, `date`, `day`, `phase`, `lesion_id`, `class_source` (1 before the review), `class` (1 or 3), `change` / `change_reason` / `review_picture` (outline review), native `voxels`, `volume_ml`, `slices`, `inplane_max_diameter_mm`, `max3d_diameter_mm`, `equivalent_diameter_mm`, `size_stratum`, `on_grid` (reaches the 1 mm grid), `in_crop_share`, `in_release` (counted: class 1 on the grid). Fragments are not rows (counted per scan in the manifest).
- `patients.csv`: `patient`, `split`, `stratum`, `scan_dates`, `course` (one letter per date: T = outlined, - = not), `scans`, `scans_usable`, `outlined_scans`, `tumours_counted`, `phases`, `span_days`, `recurrence_like`.
- These columns work with the HOPE shared scorer (`evaluation/scorer.py --release <this folder>`) for outlined scans.

## Decisions and changes (with reasons)

| # | Decision | Reason | Effect |
|---|---|---|---|
| 1 | {scope[0]} | {scope[1]} | {len(patients)} patients |
| 2 | Every CT scan of each patient, every date, any phase | keep the follow-up for longitudinal use (30 Nov 2026) | {len(manifest)} scans |
| 3 | One class "liver tumour" | CancerVerse outlines cancer only | class 1 |
| 4 | Outline pieces on 1 slice or < 5 mm in-plane -> ignore (B1) | fragments of outlines, not tumours | class 3, no instance id |
| 5 | Same format as the HOPE releases (B2): LPS, 1 mm, HU [-200, 200], automatic liver box + 20 mm | the label archive has no liver mask; crop never from a tumour | as v1.1 / v2 |
| 6 | Scans without an outline kept, `outlined` = False (B3) = no liver tumour found | the CancerVerse authors: an empty outline means the scan was reviewed and no liver tumour was found (22 Dec 2026) | image + liver only |
| 7 | Patient split 70 / 10 / 20, seed 0, strata follow-up x course (B5) | no patient in two sets | {sp(patients)} patients |
| 8 | No healthy-liver masks for now (B6) | not needed yet | - |
| 9 | Scans left out: {left} | crop impossible | exclusion.csv; their patients keep the other scans |
| 10 | {review}: outlines partly / fully outside the crop or > 200 mm | some outlines lie off the liver or are implausibly large | keep {nk} ({'mostly ' if v2 else ''}giant tumours inside the crop), {n_ign} -> class 3 (`change` in lesions.csv, `label_changes` in case.json; earlier files kept in `processed/{VER[version]['backup']}/`) |

## Notes before training or testing

1. **"Not outlined" = no liver tumour found** by the CancerVerse radiologists (pathology or follow-up used). These scans have no lesion files. Caveats from the authors: lesions < 10 mm were outlined only when the radiologists thought it needed, and treated lesions only when clearly visible and reported, so a detection there is not always a real false alarm.
2. **One phase per visit, several visits per patient.** Phases come from the scan headers and can be wrong; each scan was outlined on its own, often by another doctor. The same tumour appears on several dates: `lesions.csv` rows are appearances, not unique tumours; tumours are not matched across dates. Keep every scan of a patient in its split.
3. **Class 3 = ignore** (fragments, reviewed outlines): treat as neutral in training (nnU-Net ignore label) and evaluation.
4. The liver masks are automatic (TotalSegmentator) and can leave out tumours at the liver edge: use the crop, not `liver.nii.gz`, as the search region.
5. Lesion sizes are measured on the native scan, between voxel centres (same convention as the releases); size strata `<10`, `10-19`, `20-29`, `>=30` mm in-plane.
6. Flagged, kept scans (`exclusion.csv`, `excluded_from_split` False): {'; '.join('%s: %d' % kv for kv in flags.most_common())}.
7. Values below -200 HU are clipped, so air and the scan border look the same; the crop stops at the scan's edge.
8. Phases differ from the HOPE releases' four-phase cases: a model trained on CancerVerse sees one phase per input.

## How it was built

`data_pipeline/cancerverse/v1_list.py` (scan list, split, sizes / checksums) -> `jobs/cancerverse_download.sh` (SHA-256 per file) -> `jobs/cancerverse_{version}_liver.sh` (TotalSegmentator livers) -> `cancerverse/v1_standardise.py` -> `cancerverse/v1_outline_check.py` (pictures) -> `cancerverse/v1_relabel.py` (review applied) -> `cancerverse/v1_summary.py` (tables, checks, pictures, this README).

## Checks ({n_checked} of {n_all} scans checked one by one)

""" + "\n".join(checks) + "\n"
    with open(os.path.join(release, "README.md"), "w") as f:
        f.write(text)


if __name__ == "__main__":
    main()
