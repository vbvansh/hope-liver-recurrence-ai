#!/usr/bin/env python3
"""EXP-008: nnU-Net inputs for CancerVerse v1 (HCC): the external test folder (EXP-008a, EXP-008b) and Dataset503
(EXP-008b training = our PVP data + CancerVerse training scans). Links and small JSON / text files only.

What:
  1. <nnunet>/cancerverse_v1_test/imagesTs/<scan>_0000.nii.gz -> processed/cancerverse_v1/cases/<scan>/image.nii.gz for
     every usable OUTLINED scan of the CancerVerse v1 TEST patients (any phase; scans without an outline have no
     answer key and are never used). Case lists in <nnunet>/cancerverse_v1_test/lists/:
       first_pv.txt   main test set: each test patient's first outlined portal-venous scan (one scan per patient,
                      like our other test sets; independent patients for the bootstrap)
       pv_all.txt     every outlined portal-venous scan of the test patients (follow-up scans included)
       arterial_late.txt, arterial_early.txt, non-contrast.txt   other phases (the PVP model never saw them)
       all.txt        everything in imagesTs
  2. <nnunet>/nnUNet_raw/Dataset503_HOPELiverV11PVPCancerVerse/: imagesTr / labelsTr / imagesTs = the same links as
     Dataset502 (release v1.1, PVP only: train + validation 673, test 170) + the outlined portal-venous (and venous)
     scans of the CancerVerse v1 TRAINING patients (image.nii.gz, lesion_label.nii.gz: 0 background, 1 tumour, 3 ignore);
     dataset.json = Dataset502's (same channel, labels, reader) with the new name and count;
     <nnunet>/nnUNet_preprocessed/Dataset503_.../splits_final.json, one fold: train = Dataset502's fold-0 train + the
     CancerVerse training scans, validation = Dataset502's fold-0 validation (the official 85), so pass marks and
     paired tests compare directly with EXP-005. CancerVerse validation and test patients are never in Dataset503.
Rerunning keeps existing links; a link pointing elsewhere stops the script.

Why: EXP-008a tests the PVP model (EXP-005) on outside HCC scans; EXP-008b asks whether adding CancerVerse training
scans helps (one change vs EXP-005: more training data, same plans and settings).
Usage: python -I make_inputs.py --project <path> [--nnunet <project>/processed/nnunet] [--dry-run]
Prints counts only.
"""
import argparse
import json
import os

import pandas as pd

D502 = "Dataset502_HOPELiverV11PVP"
D503 = "Dataset503_HOPELiverV11PVPCancerVerse"
PV = ("portal_venous", "venous")
OTHER = ("arterial_late", "arterial_early", "non-contrast")


def link(src, dst, dry):
    if os.path.islink(dst):
        if os.readlink(dst) != src:
            raise SystemExit("STOP: a link points elsewhere: %s" % os.path.basename(dst))
        return 0
    if not os.path.exists(src):
        raise SystemExit("STOP: missing source for %s" % os.path.basename(dst))
    if not dry:
        os.symlink(src, dst)
    return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", required=True)
    ap.add_argument("--nnunet", default=None)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    nn = a.nnunet or os.path.join(a.project, "processed", "nnunet")
    cvr = os.path.join(a.project, "processed", "cancerverse_v1")
    m = pd.read_csv(os.path.join(cvr, "manifest.csv"))
    use = m[(~m["excluded"]) & (m["outlined"])].copy()

    # 1. CancerVerse test folder + lists
    t = use[use["split"] == "test"]
    out = os.path.join(nn, "cancerverse_v1_test")
    for sub in ("imagesTs", "lists"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    new_t = sum(link(os.path.join(cvr, "cases", c, "image.nii.gz"), os.path.join(out, "imagesTs", c + "_0000.nii.gz"), a.dry_run)
                for c in t["case_id"])
    pv = t[t["phase"].isin(PV)]
    first = pv.sort_values(["patient", "day", "case_id"]).groupby("patient").head(1)
    lists = {"first_pv": first, "pv_all": pv, "all": t}
    lists.update({ph: t[t["phase"] == ph] for ph in OTHER})
    for name, df in lists.items():
        if not a.dry_run:
            with open(os.path.join(out, "lists", name + ".txt"), "w") as f:
                f.write("".join(c + "\n" for c in sorted(df["case_id"])))
    print("CancerVerse test input: %d outlined scans of %d patients (%d new links); lists: %s" % (
        len(t), t["patient"].nunique(), new_t, ", ".join("%s %d" % (k, len(v)) for k, v in lists.items())))

    # 2. Dataset503 = Dataset502 + CancerVerse training scans (portal-venous / venous, outlined)
    raw502 = os.path.join(nn, "nnUNet_raw", D502)
    raw503 = os.path.join(nn, "nnUNet_raw", D503)
    pre503 = os.path.join(nn, "nnUNet_preprocessed", D503)
    for sub in ("imagesTr", "labelsTr", "imagesTs"):
        os.makedirs(os.path.join(raw503, sub), exist_ok=True)
    os.makedirs(pre503, exist_ok=True)
    n = {"imagesTr": 0, "labelsTr": 0, "imagesTs": 0}
    for sub in n:
        for f in sorted(os.listdir(os.path.join(raw502, sub))):
            p = os.path.join(raw502, sub, f)
            src = os.readlink(p) if os.path.islink(p) else os.path.abspath(p)   # zero-filled images are real files
            n[sub] += link(src, os.path.join(raw503, sub, f), a.dry_run)
    tr = use[(use["split"] == "train") & use["phase"].isin(PV)]
    new_cv = 0
    for c in tr["case_id"]:
        new_cv += link(os.path.join(cvr, "cases", c, "image.nii.gz"), os.path.join(raw503, "imagesTr", c + "_0000.nii.gz"), a.dry_run)
        link(os.path.join(cvr, "cases", c, "lesion_label.nii.gz"), os.path.join(raw503, "labelsTr", c + ".nii.gz"), a.dry_run)
    s502 = json.load(open(os.path.join(nn, "nnUNet_preprocessed", D502, "splits_final.json")))[0]
    folds = [{"train": sorted(s502["train"] + list(tr["case_id"])), "val": sorted(s502["val"])}]
    dj = json.load(open(os.path.join(raw502, "dataset.json")))
    dj["name"] = D503
    dj["description"] = ("HOPE release v1.1 PVP (Dataset502: train + validation 673, test 170) + CancerVerse v1 (HCC) training "
                         "patients' outlined portal-venous scans (%d); labels as Dataset502 (CancerVerse: 1 tumour, 3 ignore); "
                         "CancerVerse licence CC BY-NC-ND 4.0: research only, never share files or weights" % len(tr))
    dj["numTraining"] = int(dj["numTraining"]) + len(tr)
    if not a.dry_run:
        json.dump(dj, open(os.path.join(raw503, "dataset.json"), "w"), indent=2)
        json.dump(folds, open(os.path.join(pre503, "splits_final.json"), "w"), indent=1)
    ntr = len(os.listdir(os.path.join(raw503, "imagesTr")))
    print("Dataset503: %d training cases (Dataset502 %d + CancerVerse %d scans of %d training patients), fold 0 train %d / "
          "validation %d, test images %d; new links: %s + CancerVerse %d" % (
              dj["numTraining"], dj["numTraining"] - len(tr), len(tr), tr["patient"].nunique(), len(folds[0]["train"]),
              len(folds[0]["val"]), len(os.listdir(os.path.join(raw503, "imagesTs"))), n, new_cv))
    if not a.dry_run and ntr != dj["numTraining"]:
        raise SystemExit("STOP: imagesTr holds %d files, dataset.json says %d" % (ntr, dj["numTraining"]))
    leak = set(folds[0]["train"]) & set(use[use["split"] != "train"]["case_id"])
    if leak:
        raise SystemExit("STOP: %d CancerVerse validation / test scans in the training fold" % len(leak))


if __name__ == "__main__":
    main()
