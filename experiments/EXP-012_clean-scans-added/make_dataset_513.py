#!/usr/bin/env python3
"""EXP-012: nnU-Net Dataset513 = model B's training pairs (Dataset512) + the added pairs with a clean scan.

What: (1) Dataset513_EXP012_WithPriorClean: the same links as Dataset512 (training, validation and test pairs) plus
links to the added TRAINING pairs (tumour appears / gone / clean, portal-venous on both dates; their label maps and
aligned earlier scans come from EXP-011's make_extra_tests.py --split train). Fold 0: training = Dataset512's + the
added pairs, validation = Dataset512's validation pairs, unchanged. So the added training pairs are the only change.
(2) a validation release for the SECOND pass mark (val_all/): the validation pairs of EXP-011b + the clean validation
pairs (make_extra_tests.py --split val): cases/ (links), lesions.csv, manifest.csv, lists/val_passmark.txt (EXP-011b's
list + at most 3 added pairs per patient, seed 0), lists/val_passmark_pairlevel.txt (without unsure-only pairs),
lists/groups.csv.
Checks (stop with an error): no patient in two of training / validation / test over all pairs used, no pair twice, no
broken link, every training image pair and label map on one grid is left to nnU-Net's own integrity check.

Outputs: <nnunet>/nnUNet_raw/Dataset513_*/, <nnunet>/nnUNet_preprocessed/Dataset513_*/splits_final.json,
<HOPE_ROOT>/outputs/experiments/EXP-012/val_all/. Links and tables only; rerunning gives the same result.
Usage: python -I make_dataset_513.py [--project <HOPE_ROOT>] [--added <EXP-012 folder>] [--nnunet <base>] [--source <base>]
"""
import argparse
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "EXP-011_longitudinal-new-tumours"))
from make_pair_datasets import link  # noqa: E402
SRC, NEW = "Dataset512_EXP011B_WithPrior", "Dataset513_EXP012_WithPriorClean"


def ids(path):
    return [l.strip() for l in open(path) if l.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--added", default=None, help="folder with train_added/ and val_added/ (default outputs/experiments/EXP-012)")
    ap.add_argument("--images", default=None, help="folder with train/B and val/B (default processed/nnunet/exp012_added)")
    ap.add_argument("--nnunet", default=None, help="nnU-Net base to write to (default processed/nnunet)")
    a = ap.parse_args()
    P = a.project
    E = os.path.join(P, "outputs", "experiments")
    added = a.added or os.path.join(E, "EXP-012")
    images = a.images or os.path.join(P, "processed", "nnunet", "exp012_added")
    base = a.nnunet or os.path.join(P, "processed", "nnunet")
    src_raw = os.path.join(P, "processed", "nnunet", "nnUNet_raw", SRC)
    src_split = json.load(open(os.path.join(P, "processed", "nnunet", "nnUNet_preprocessed", SRC, "splits_final.json")))
    if len(src_split) != 1:
        sys.exit("STOP: %s has %d folds, expected 1" % (SRC, len(src_split)))
    main_rel = os.path.join(E, "EXP-011b", "pair_release")
    M = pd.read_csv(os.path.join(main_rel, "manifest.csv"))
    X = pd.read_csv(os.path.join(E, "EXP-011b", "extra_release", "manifest.csv"))
    T = pd.read_csv(os.path.join(added, "train_added", "manifest.csv"))
    V = pd.read_csv(os.path.join(added, "val_added", "manifest.csv"))
    if set(T.split) != {"train"} or set(V.split) != {"val"} or not (T.pvpv.all() and V.pvpv.all()):
        sys.exit("STOP: the added pairs are not portal-venous training / validation pairs")
    allp = pd.concat([d[["case_id", "patient", "split"]] for d in (M, X, T, V)])
    if allp.case_id.duplicated().any():
        sys.exit("STOP: a pair is used twice")
    if (allp.groupby("patient").split.nunique() > 1).any():
        sys.exit("STOP: a patient is in more than one split")

    # ---- nnU-Net raw dataset
    d, made = os.path.join(base, "nnUNet_raw", NEW), 0
    for sub in ("imagesTr", "labelsTr", "imagesTs"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
        for f in os.listdir(os.path.join(src_raw, sub)):
            made += link(os.readlink(os.path.join(src_raw, sub, f)), os.path.join(d, sub, f))
    for i in T.case_id:
        for c in range(2):
            made += link(os.readlink(os.path.join(images, "train", "B", "%s_%04d.nii.gz" % (i, c))),
                         os.path.join(d, "imagesTr", "%s_%04d.nii.gz" % (i, c)))
        made += link(os.path.join(added, "train_added", "cases", i, "lesion_label.nii.gz"), os.path.join(d, "labelsTr", i + ".nii.gz"))
    train, val = sorted(src_split[0]["train"] + list(T.case_id)), src_split[0]["val"]
    n = len(train) + len(val)
    have = {s: os.listdir(os.path.join(d, s)) for s in ("imagesTr", "labelsTr", "imagesTs")}
    if len(have["labelsTr"]) != n or len(have["imagesTr"]) != 2 * n:
        sys.exit("STOP: %d label and %d image links for %d pairs (left-overs of an earlier run?)" % (
            len(have["labelsTr"]), len(have["imagesTr"]), n))
    broken = sum(not os.path.exists(os.path.join(d, s, f)) for s in have for f in have[s])
    if broken:
        sys.exit("STOP: %d broken links" % broken)
    js = json.load(open(os.path.join(src_raw, "dataset.json")))
    js.update(name=NEW, numTraining=n, description="EXP-012: Dataset512 (model B of EXP-011b) + training pairs with a clean scan "
              "(tumour appears / gone / clean, both portal-venous); validation and test pairs unchanged; 3 = ignore")
    json.dump(js, open(os.path.join(d, "dataset.json"), "w"), indent=1)
    pre = os.path.join(base, "nnUNet_preprocessed", NEW)
    os.makedirs(pre, exist_ok=True)
    json.dump([{"train": train, "val": val}], open(os.path.join(pre, "splits_final.json"), "w"), indent=1)

    # ---- validation release for the second pass mark
    rel = os.path.join(added, "val_all")
    os.makedirs(os.path.join(rel, "cases"), exist_ok=True)
    os.makedirs(os.path.join(rel, "lists"), exist_ok=True)
    Mv = M[M.split == "val"]
    for r, frame in ((main_rel, Mv), (os.path.join(added, "val_added"), V)):
        for i in frame.case_id:
            link(os.path.realpath(os.path.join(r, "cases", i)), os.path.join(rel, "cases", i))
    L = pd.concat([pd.read_csv(os.path.join(main_rel, "lesions.csv")), pd.read_csv(os.path.join(added, "val_added", "lesions.csv"))])
    man = pd.concat([Mv, V])
    L[L.case_id.isin(man.case_id)].to_csv(os.path.join(rel, "lesions.csv"), index=False, lineterminator="\n")
    man[["case_id", "dataset", "diagnosis", "pair_label", "patient", "split", "version"]].to_csv(
        os.path.join(rel, "manifest.csv"), index=False, lineterminator="\n")
    man[["case_id", "patient"]].rename(columns={"patient": "group"}).to_csv(
        os.path.join(rel, "lists", "groups.csv"), index=False, lineterminator="\n")
    pick = pd.concat([g.sample(min(3, len(g)), random_state=0) for _, g in V.groupby("patient")])
    marks = sorted(set(ids(os.path.join(main_rel, "lists", "val_passmark.txt"))) | set(pick.case_id))
    unsure = set(man[man.pair_label == "unsure_only"].case_id)
    for name, x in (("val_passmark", marks), ("val_passmark_pairlevel", [i for i in marks if i not in unsure])):
        open(os.path.join(rel, "lists", name + ".txt"), "w").write("\n".join(x) + "\n")

    c = T.type.value_counts()
    print("Dataset513: training %d = %d of model B + %d added (appears %d, gone %d, clean %d; %d patients, %d of them not in B's training); "
          "validation %d and test %d unchanged; %d new links, 0 broken" % (
              len(train), len(src_split[0]["train"]), len(T), c.get("appears", 0), c.get("gone", 0), c.get("clean", 0),
              T.patient.nunique(), len(set(T.patient) - set(M[M.split == "train"].patient)), len(val), len(have["imagesTs"]) // 2, made))
    print("second pass mark: %d validation pairs (%d of EXP-011b + %d added of %d)" % (
        len(marks), len(marks) - len(pick), len(pick), len(V)))


if __name__ == "__main__":
    main()
