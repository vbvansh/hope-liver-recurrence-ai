#!/usr/bin/env python3
"""EXP-007: add 5 cross-validation folds (folds 1-5) to nnU-Net's splits_final.json, keeping fold 0 (official split).

What: the patients of fold 0 (train + validation, 673 for release v1.1; the test set is never in this file) are split
into --nfolds groups by patient, stratified like the official split: the strata of data_pipeline/splits/v1 (column
`stratum` of splits.csv: dataset x tumour type x lesion count x size bin, coarser where small). Within each stratum the
patients are shuffled (seed 0); the strata are then laid end to end and dealt to the folds in turn, so every fold gets
its share of every stratum and the fold sizes differ by at most one. Fold k (1..n) = validation: group k, training: the
other groups. The same folds are written to every --preprocessed folder given (4-phase and PVP datasets), so both
models see exactly the same patients in each fold.

Safety: fold 0 is never changed; the original file is copied once to splits_final_official_only.json; a rerun
recomputes the folds and only confirms them (it refuses when different folds are already there). nnU-Net would
otherwise make a random 80:20 split for a fold missing from the file (experiments/nnunet_run.sh refuses that too).

Outputs: the updated splits_final.json files; --summary: folds summary (counts only: patients per dataset and tumour
type, lesions of classes 1-2 in the release, lesions < 20 mm).
Usage: python -I make_folds.py --preprocessed <nnUNet_preprocessed/Dataset501_...> [<...Dataset502_...>]
           --splits-csv data_pipeline/splits/v1/splits.csv --lesions <processed/v1/lesions.csv> [--nfolds 5]
           [--summary <md>] [--dry-run]
"""
import argparse
import csv
import json
import os
import shutil
from collections import Counter

import numpy as np


def make_folds(cases, stratum, nfolds, seed=0):
    rng = np.random.default_rng(seed)
    order = []
    for st in sorted({stratum[c] for c in cases}):
        ids = sorted(c for c in cases if stratum[c] == st)
        rng.shuffle(ids)
        order += ids
    group = {c: i % nfolds for i, c in enumerate(order)}
    return [{"train": sorted(c for c in cases if group[c] != k), "val": sorted(c for c in cases if group[c] == k)}
            for k in range(nfolds)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--preprocessed", nargs="+", required=True)
    ap.add_argument("--splits-csv", required=True)
    ap.add_argument("--lesions", default=None, help="release lesions.csv for the summary counts")
    ap.add_argument("--nfolds", type=int, default=5)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--summary", default=None)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    rows = {r["case_id"]: r for r in csv.DictReader(open(a.splits_csv))}
    files = [os.path.join(p, "splits_final.json") for p in a.preprocessed]
    splits = [json.load(open(f)) for f in files]
    fold0 = splits[0][0]
    if any(s[0] != fold0 for s in splits):
        raise SystemExit("STOP: fold 0 differs between the datasets given")
    cases = sorted(set(fold0["train"]) | set(fold0["val"]))
    missing = [c for c in cases if c not in rows]
    if missing:
        raise SystemExit("STOP: %d cases have no stratum in %s" % (len(missing), a.splits_csv))
    folds = make_folds(cases, {c: rows[c]["stratum"] for c in cases}, a.nfolds, a.seed)
    assert sorted(c for f in folds for c in f["val"]) == cases
    for f, s in zip(files, splits):
        if len(s) > 1:
            if s[1:] != folds:
                raise SystemExit("STOP: %s already holds other folds 1..; not changed" % os.path.basename(os.path.dirname(f)))
            print("%s: folds 1-%d already present and identical" % (os.path.basename(os.path.dirname(f)), a.nfolds))
            continue
        if a.dry_run:
            print("%s: would add folds 1-%d (dry run)" % (os.path.basename(os.path.dirname(f)), a.nfolds))
            continue
        backup = os.path.join(os.path.dirname(f), "splits_final_official_only.json")
        if not os.path.exists(backup):
            shutil.copy2(f, backup)
        part = f + ".part%d" % os.getpid()
        with open(part, "w") as fh:
            json.dump(s[:1] + folds, fh, indent=1)
        os.replace(part, f)
        print("%s: folds 1-%d added (fold 0 unchanged)" % (os.path.basename(os.path.dirname(f)), a.nfolds))

    les = Counter()
    small = Counter()
    if a.lesions:
        fold_of = {c: k + 1 for k, f in enumerate(folds) for c in f["val"]}
        for r in csv.DictReader(open(a.lesions)):
            if r["case_id"] in fold_of and r["in_release"] == "True" and r["class"] in ("1", "2"):
                les[fold_of[r["case_id"]]] += 1
                small[fold_of[r["case_id"]]] += float(r["inplane_max_diameter_mm"]) < 20
    lines = ["# EXP-007 cross-validation folds (counts only)", "",
             "%d patients (official train + validation; test never included), %d folds by patient, stratified like the "
             "official split (seed %d). Fold k = validation group k; fold 0 = official split, unchanged." % (len(cases), a.nfolds, a.seed), "",
             "| Fold | Patients (validation) | Training patients | MCT-LTDiag | PLC-CECT | Tumour types | Lesions (classes 1-2) | Lesions < 20 mm |",
             "|---|---|---|---|---|---|---|---|"]
    for k, f in enumerate(folds, 1):
        ds = Counter(rows[c]["dataset"] for c in f["val"])
        dg = Counter(rows[c]["diagnosis"] for c in f["val"])
        lines.append("| %d | %d | %d | %d | %d | %s | %s | %s |" % (
            k, len(f["val"]), len(f["train"]), ds["MCT-LTDiag"], ds["PLC-CECT"],
            ", ".join("%s %d" % kv for kv in sorted(dg.items())), les[k] if a.lesions else "-", small[k] if a.lesions else "-"))
    if a.lesions:
        lines.append("| all | %d | | | | | %d | %d |" % (len(cases), sum(les.values()), sum(small.values())))
    text = "\n".join(lines) + "\n"
    print(text)
    if a.summary:
        os.makedirs(os.path.dirname(os.path.abspath(a.summary)), exist_ok=True)
        open(a.summary, "w").write(text)


if __name__ == "__main__":
    main()
