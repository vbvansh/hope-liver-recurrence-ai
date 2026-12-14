#!/usr/bin/env python3
"""CancerVerse version 1 (HCC): the list of every CT scan of the HCC patients with a liver tumour outline, their
patient-level split, and each file's exact size and SHA-256 (metadata only, no images read).

What: HCC = liver-outline patients whose ICD-10 codes include C22.0 (icd_group "HCC (C22.0)" in
outputs/cancerverse/liver_masks/liver_patients.csv; patients with a second code are counted here, as in the
CancerVerse note). Every CT scan of these patients in the metadata: any phase, every date, with or without an outline
(decision 30 Nov 2026). Per scan: date, day since the patient's first dated scan, phase, outlined (liver_lesion mask
not empty), mask voxels, lesions (pieces on >= 2 slices and >= 5 mm, the counting of the CancerVerse note).
Patient split 70 / 10 / 20, seed 0 (decision B5): strata = follow-up (1 / 2-3 / >= 4 scan dates) x course
(recurrence-like = tumour -> none -> tumour across dates, or not); within each stratum patients are shuffled and
assigned by largest remainder, so every split gets its share of each stratum; all scans of a patient share its split.

Why: the input of the version 1 build (download, liver masks, standardisation, checks).

Outputs: outputs/cancerverse/v1_hcc/scans.csv (one row per scan), patients.csv (one row per patient),
split_summary.md (counts only); outputs/cancerverse/subsets/v1_hcc_all.csv (cv_id, patient, date, phase, outlined,
n_lesions, size_bytes, sha256) for data_pipeline/jobs/cancerverse_download.sh. Patient and scan ids stay on disk
(licence CC BY-NC-ND 4.0: research only, no redistribution). Login node, ~2 min (Hugging Face metadata API).

Version 2 (decided 30 Nov 2026, built from 14 Dec 2026): --version v2 lists every OTHER liver-outline patient (not HCC:
metastases, ICC, other cancers, no code), with the same split rule, into outputs/cancerverse/v2_general/ (+ the column
icd_group) and subsets/v2_general_all.csv, and cuts it into download batches of about --batch-gb GB (whole patients,
in patient order) as subsets/v2_batch_<k>.csv, because the raw scans do not fit the free storage at once.

Usage: python -I data_pipeline/cancerverse/v1_list.py [--root <project path>] [--version v1|v2] [--batch-gb 190]
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "explore"))
from cancerverse_subsets import file_info  # noqa: E402

P, ID = "Patient ID", "CancerVerse ID"
SPLITS = (("train", 0.7), ("val", 0.1), ("test", 0.2))


def split_patients(strata, seed=0):
    """strata: {patient: stratum}. Largest-remainder 70 / 10 / 20 within each stratum, seed 0."""
    rng = np.random.default_rng(seed)
    out = {}
    for s in sorted(set(strata.values())):
        pats = sorted(p for p, v in strata.items() if v == s)
        rng.shuffle(pats)
        n = len(pats)
        exact = [n * f for _, f in SPLITS]
        k = [int(np.floor(e)) for e in exact]
        for i in sorted(range(len(k)), key=lambda i: -(exact[i] - k[i]))[:n - sum(k)]:
            k[i] += 1
        pos = 0
        for (name, _), m in zip(SPLITS, k):
            for p in pats[pos:pos + m]:
                out[p] = name
            pos += m
    return out


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(here, "..", "..", "..", "others")))
    ap.add_argument("--version", choices=["v1", "v2"], default="v1", help="v1 = HCC (default), v2 = every other liver-outline patient")
    ap.add_argument("--batch-gb", type=float, default=190.0, help="v2 only: download batch size")
    args = ap.parse_args()
    cvo = os.path.join(args.root, "outputs", "cancerverse")
    lp = pd.read_csv(os.path.join(cvo, "liver_masks", "liver_patients.csv"))
    is_hcc = lp["icd_group"] == "HCC (C22.0)"
    hcc = set(lp.loc[is_hcc if args.version == "v1" else ~is_hcc, P])   # the patient set of this version
    group = dict(zip(lp[P], lp["icd_group"]))
    name = "v1_hcc" if args.version == "v1" else "v2_general"
    meta = pd.read_csv(os.path.join(args.root, "data", "CancerVerse", "metadata", "CancerVerse_dataset_metadata.csv"),
                       usecols=[ID, P, "phase", "exam_date"], low_memory=False)
    meta = meta[meta[P].isin(hcc)].copy()
    scans = pd.read_csv(os.path.join(cvo, "liver_masks", "scans.csv"))
    scans = scans[scans["mask"] == "liver_lesion"].set_index("cv_id")["voxels"]
    les = pd.read_csv(os.path.join(cvo, "liver_masks", "lesions.csv"))
    les = les[(les["mask"] == "liver_lesion") & (les["slices"] >= 2) & (les["inplane_max_diameter_mm"] >= 5)]
    nles = les.groupby("cv_id").size()

    meta["date"] = pd.to_datetime(meta["exam_date"], errors="coerce")
    meta["mask_voxels"] = meta[ID].map(scans)
    meta["outlined"] = meta["mask_voxels"].fillna(0) > 0
    meta["mask_read"] = meta["mask_voxels"].notna()
    meta["n_lesions"] = meta[ID].map(nles).fillna(0).astype(int)
    first = meta.groupby(P)["date"].transform("min")
    meta["day"] = (meta["date"] - first).dt.days

    # per patient: number of scan dates and tumour course over dates (T = any outlined scan that date)
    dated = meta[meta["date"].notna()]
    seq = dated.groupby([P, "date"])["outlined"].any().groupby(level=0).apply(
        lambda s: "".join("T" if x else "-" for x in s))
    ndates = dated.groupby(P)["date"].nunique()
    recur = {p: ("T" in s and "-" in s[s.index("T"):s.rindex("T") + 1]) for p, s in seq.items()}
    strata = {}
    for p in sorted(hcc):
        nd = int(ndates.get(p, 0))
        fu = "1 date" if nd <= 1 else "2-3 dates" if nd <= 3 else ">=4 dates"
        strata[p] = "%s, %s" % (fu, "recurrence-like" if recur.get(p, False) else "other")
    split = split_patients(strata)
    meta["split"] = meta[P].map(split)

    info = file_info(sorted(meta[ID]))
    meta["size_bytes"] = meta[ID].map(lambda c: info.get(c, (0, ""))[0])
    meta["sha256"] = meta[ID].map(lambda c: info.get(c, (0, ""))[1])
    missing = int((meta["size_bytes"] == 0).sum())

    out = os.path.join(cvo, name)
    os.makedirs(out, exist_ok=True)
    meta = meta.sort_values([P, "date", ID])
    meta["date"] = meta["date"].dt.strftime("%Y-%m-%d")
    meta.rename(columns={ID: "cv_id", P: "patient"})[
        ["cv_id", "patient", "split", "date", "day", "phase", "outlined", "mask_read", "mask_voxels", "n_lesions",
         "size_bytes", "sha256"]].to_csv(os.path.join(out, "scans.csv"), index=False)
    pts = pd.DataFrame({"patient": sorted(hcc)})
    pts["split"] = pts["patient"].map(split)
    pts["stratum"] = pts["patient"].map(strata)
    pts["scan_dates"] = pts["patient"].map(ndates).fillna(0).astype(int)
    pts["course"] = pts["patient"].map(seq).fillna("")
    if args.version == "v2":
        pts["icd_group"] = pts["patient"].map(group)
    pts.to_csv(os.path.join(out, "patients.csv"), index=False)
    meta.rename(columns={ID: "cv_id", P: "patient"})[
        ["cv_id", "patient", "date", "phase", "outlined", "n_lesions", "size_bytes", "sha256"]].to_csv(
        os.path.join(cvo, "subsets", name + "_all.csv"), index=False)
    batches = []
    if args.version == "v2":   # whole patients, in patient order, about --batch-gb GB each
        size = meta.groupby(P)["size_bytes"].sum()
        k, acc, of = 1, 0.0, {}
        for p in sorted(size.index):
            if acc > 0 and acc + size[p] / 1e9 > args.batch_gb:
                k, acc = k + 1, 0.0
            of[p] = k
            acc += size[p] / 1e9
        sub = meta.rename(columns={ID: "cv_id", P: "patient"})
        for b in range(1, k + 1):
            part = sub[sub["patient"].map(of) == b]
            part[["cv_id", "patient", "date", "phase", "outlined", "n_lesions", "size_bytes", "sha256"]].to_csv(
                os.path.join(cvo, "subsets", "v2_batch_%d.csv" % b), index=False)
            batches.append((b, part["patient"].nunique(), len(part), part["size_bytes"].sum() / 1e9))

    lines = ["# CancerVerse version %s: scans and patient split (counts only)" % ("1 (HCC)" if args.version == "v1" else "2 (all other liver-outline patients)"), "",
             "Patients %d, CT scans %d (outlined %d, not outlined %d, mask not read %d, no date %d), %.1f GB%s." % (
                 len(hcc), len(meta), int(meta["outlined"].sum()), int((~meta["outlined"] & meta["mask_read"]).sum()),
                 int((~meta["mask_read"]).sum()), int(meta["date"].isna().sum()), meta["size_bytes"].sum() / 1e9,
                 " (%d sizes missing)" % missing if missing else ""), "",
             "| Split | Patients | Scans | Outlined scans | Patients with >= 2 dates | Recurrence-like patients | Lesions on outlined scans | GB |",
             "|---|---|---|---|---|---|---|---|"]
    for name, _ in SPLITS:
        s = meta[meta["split"] == name]
        ps = pts[pts["split"] == name]
        lines.append("| %s | %d | %d | %d | %d | %d | %d | %.1f |" % (
            name, len(ps), len(s), int(s["outlined"].sum()), int((ps["scan_dates"] >= 2).sum()),
            int(ps["stratum"].str.endswith("recurrence-like").sum()), int(s["n_lesions"].sum()),
            s["size_bytes"].sum() / 1e9))
    lines += ["", "| Stratum | Patients | train / val / test |", "|---|---|---|"]
    for st in sorted(set(strata.values())):
        ps = pts[pts["stratum"] == st]
        lines.append("| %s | %d | %s |" % (st, len(ps), " / ".join(str(int((ps["split"] == n).sum()))
                                                                    for n, _ in SPLITS)))
    lines += ["", "Phases: " + ", ".join("%s %d" % kv for kv in meta["phase"].fillna("not recorded")
                                         .value_counts().items()), ""]
    if args.version == "v2":
        lines += ["| Cancer group (ICD-10) | Patients |", "|---|---|"]
        lines += ["| %s | %d |" % kv for kv in pts["icd_group"].value_counts().items()]
        lines += ["", "| Download batch | Patients | Scans | GB |", "|---|---|---|---|"]
        lines += ["| %d | %d | %d | %.1f |" % t for t in batches] + [""]
    with open(os.path.join(out, "split_summary.md"), "w") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
