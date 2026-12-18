#!/usr/bin/env python3
"""EXP-011b: the scoring dataset ("pair release") and the nnU-Net inputs of models A and B, from the EXP-011a pairs.

Pairs used: the main set (portal-venous on both dates) with stored aligned files and step-4 labels, except pairs whose
alignment is unreliable (flagged and not judged good, or judged poor / unusable: all their tumours are unsure). Every
pair keeps its patient's split (C1). Nothing is copied: images and labels are links.

  pair release (--release, default <HOPE_ROOT>/outputs/experiments/EXP-011b/pair_release/), read by evaluation/scorer.py:
    cases -> ../../EXP-011a/labels/maps (one link: <pair_id>/lesion_label.nii.gz 0 / 1 new / 2 already there / 3 unsure
             or ignore, lesion_instances.nii.gz)
    lesions.csv   case_id (pair), lesion_id, class, inplane_max_diameter_mm (native later scan), in_release
    manifest.csv  case_id, dataset, diagnosis (NEW = at least one new tumour, CN = none), pair_label, patient, split
    lists/        train / val / test.txt; val_passmark.txt (at most 3 pairs per patient, seed 0: pass marks are chosen on
                  it so one patient with many pairs cannot set them); val_pairlevel.txt, test_pairlevel.txt (pairs with
                  only unsure tumours left out of the pair-level analysis); groups.csv (case_id, group = patient) for
                  evaluation/compare.py --groups
    Scoring views (C3): lenient = scorer --positive 1 (already-there tumours neutral); strict = --positive 1
    --background-classes 2 (a detection on an already-there tumour is a false alarm); all tumours = --positive 1,2.
  nnU-Net raw (--nnunet-raw, default <HOPE_ROOT>/processed/nnunet/nnUNet_raw):
    Dataset511_EXP011A_CurrentOnly: imagesTr/<pair>_0000 = later scan; Dataset512_EXP011B_WithPrior: + <pair>_0001 =
    earlier scan aligned onto it (uncovered = -200 HU); labelsTr/<pair> = the step-4 label map (3 = nnU-Net ignore);
    imagesTs = test pairs; dataset.json; nnUNet_preprocessed/Dataset51x/splits_final.json: fold 0 = train / val pairs.
Rerunning rewrites the tables and adds missing links; an existing link that points elsewhere stops the run.

Usage: python -I make_pair_datasets.py [--versions v1 v2] [--release <dir>] [--nnunet-raw <dir>] [--nnunet-pre <dir>]
"""
import argparse
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATASETS = {"A": (511, "Dataset511_EXP011A_CurrentOnly", 1), "B": (512, "Dataset512_EXP011B_WithPrior", 2)}
LABELS = {"background": 0, "new": 1, "already_there": 2, "ignore": 3}


def link(target, path):
    if os.path.islink(path):
        if os.readlink(path) != target:
            sys.exit("STOP: %s points elsewhere" % path)
        return 0
    os.symlink(target, path)
    return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--versions", nargs="+", default=["v1", "v2"])
    ap.add_argument("--release", default=None)
    ap.add_argument("--nnunet-raw", default=None)
    ap.add_argument("--nnunet-pre", default=None)
    a = ap.parse_args()
    P = a.project
    E = os.path.join(P, "outputs", "experiments")
    rel = a.release or os.path.join(E, "EXP-011b", "pair_release")
    raw = a.nnunet_raw or os.path.join(P, "processed", "nnunet", "nnUNet_raw")
    pre = a.nnunet_pre or os.path.join(P, "processed", "nnunet", "nnUNet_preprocessed")
    pairs = pd.read_csv(os.path.join(E, "EXP-011a", "pairs", "pairs.csv"))
    lp = pd.read_csv(os.path.join(E, "EXP-011a", "labels", "pairs.csv")).set_index("pair_id")
    T = pd.read_csv(os.path.join(E, "EXP-011a", "labels", "tumours.csv"))
    maps = os.path.join(E, "EXP-011a", "labels", "maps")
    aligned = os.path.join(E, "EXP-011a", "aligned")
    use = pairs[(pairs.set == "main") & pairs.version.isin(a.versions) & pairs.pair_id.isin(lp.index)].copy()
    use = use[~use.pair_id.map(lp.unreliable).astype(bool)]
    use = use[[os.path.exists(os.path.join(aligned, p, "prior_on_current.nii.gz")) and
               os.path.exists(os.path.join(maps, p, "lesion_label.nii.gz")) for p in use.pair_id]]
    use["pair_label"] = use.pair_id.map(lp.pair_label)
    print("pairs: %d main pairs labelled, %d used (unreliable alignment left out: %d)" % (
        int(((pairs.set == "main") & pairs.pair_id.isin(lp.index)).sum()), len(use), int(lp.unreliable.astype(bool).sum())))
    # ---- pair release
    os.makedirs(os.path.join(rel, "lists"), exist_ok=True)
    link(os.path.relpath(maps, rel), os.path.join(rel, "cases"))
    t = T[T.pair_id.isin(use.pair_id)]
    cls = t.label.map({"new": 1, "already there": 2, "unsure": 3})
    pd.DataFrame({"case_id": t.pair_id, "lesion_id": t.tumour_id, "class": cls, "inplane_max_diameter_mm": t.inplane_max_diameter_mm,
                  "size_stratum": t.size_stratum, "in_release": cls < 3}).to_csv(os.path.join(rel, "lesions.csv"), index=False, lineterminator="\n")
    pd.DataFrame({"case_id": use.pair_id, "dataset": "CancerVerse_" + use.version, "diagnosis": use.pair_label.map(lambda l: "NEW" if l == "new" else "CN"),
                  "pair_label": use.pair_label, "patient": use.patient, "split": use.split, "version": use.version}).to_csv(
        os.path.join(rel, "manifest.csv"), index=False, lineterminator="\n")
    for sp in ("train", "val", "test"):
        ids = sorted(use[use.split == sp].pair_id)
        open(os.path.join(rel, "lists", sp + ".txt"), "w").write("\n".join(ids) + "\n")
        if sp != "train":
            ok = sorted(use[(use.split == sp) & (use.pair_label != "unsure_only")].pair_id)
            open(os.path.join(rel, "lists", sp + "_pairlevel.txt"), "w").write("\n".join(ok) + "\n")
    v = use[use.split == "val"]
    vp = pd.concat([g.sample(min(3, len(g)), random_state=0) for _, g in v.groupby("patient")]) if len(v) else v
    open(os.path.join(rel, "lists", "val_passmark.txt"), "w").write("\n".join(sorted(vp.pair_id)) + "\n")
    use[["pair_id", "patient"]].rename(columns={"pair_id": "case_id", "patient": "group"}).to_csv(
        os.path.join(rel, "lists", "groups.csv"), index=False, lineterminator="\n")
    # ---- nnU-Net raw datasets (links) + splits
    made = 0
    trval = use[use.split.isin(["train", "val"])]
    for key, (num, name, nch) in DATASETS.items():
        d = os.path.join(raw, name)
        for sub in ("imagesTr", "labelsTr", "imagesTs"):
            os.makedirs(os.path.join(d, sub), exist_ok=True)
        for r in use.itertuples():
            img = os.path.join(P, "processed", "cancerverse_%s" % r.version, "cases", r.current_scan, "image.nii.gz")
            chans = [img] + ([os.path.join(aligned, r.pair_id, "prior_on_current.nii.gz")] if nch == 2 else [])
            sub = "imagesTs" if r.split == "test" else "imagesTr"
            for c, src in enumerate(chans):
                made += link(src, os.path.join(d, sub, "%s_%04d.nii.gz" % (r.pair_id, c)))
            if r.split != "test":
                made += link(os.path.join(maps, r.pair_id, "lesion_label.nii.gz"), os.path.join(d, "labelsTr", r.pair_id + ".nii.gz"))
        js = {"channel_names": {str(c): "CT" for c in range(nch)}, "labels": LABELS, "numTraining": len(trval),
              "file_ending": ".nii.gz", "name": name,
              "description": "EXP-011b model %s: %s; labels from EXP-011a step 4 (rule D4), 3 = ignore" % (
                  key, "later scan only" if nch == 1 else "later scan + earlier scan aligned onto it")}
        json.dump(js, open(os.path.join(d, "dataset.json"), "w"), indent=1)
        os.makedirs(os.path.join(pre, name), exist_ok=True)
        json.dump([{"train": sorted(trval[trval.split == "train"].pair_id), "val": sorted(trval[trval.split == "val"].pair_id)}],
                  open(os.path.join(pre, name, "splits_final.json"), "w"), indent=1)
    c = use.split.value_counts()
    print("pair release: %d pairs (train %d / val %d / test %d), %d tumour rows (new %d, already there %d, unsure %d); "
          "val pass-mark list %d pairs of %d patients; nnU-Net: 2 datasets, %d new links" % (
              len(use), c.get("train", 0), c.get("val", 0), c.get("test", 0), len(t), int((cls == 1).sum()), int((cls == 2).sum()),
              int((cls == 3).sum()), len(vp), v.patient.nunique(), made))


if __name__ == "__main__":
    main()
