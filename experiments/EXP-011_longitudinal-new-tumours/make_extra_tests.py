#!/usr/bin/env python3
"""EXP-011b: the three test-only pair types (data lead, 22 Dec 2026), as a scoring dataset and as model inputs.

Types (test split only, no retraining; an empty CancerVerse mask = reviewed, no liver tumour):
  appears  earlier mask empty -> later scan with tumour (set prior_not_outlined): every tumour is new when the earlier
           scan covers it (rule D4 through label_tumours.label_pair; tumours not covered = unsure)
  gone     earlier scan with tumour -> later mask empty: nothing to find
  clean    both masks empty: nothing to find
Pairs whose alignment is flagged or was judged poor are left out, as in the main set (model B needs the aligned scan;
A is scored on the same pairs).

Outputs:
  --release (default <HOPE_ROOT>/outputs/experiments/EXP-011b/extra_release/), read by evaluation/scorer.py:
    cases/<pair_id>/{lesion_label,lesion_instances}.nii.gz (all zero for gone / clean), lesions.csv, manifest.csv
    (diagnosis NEW = at least one new tumour, CN = none), lists/{appears,gone,clean}.txt, lists/<type>_pvpv.txt
    (portal-venous on both dates, like the main set), lists/all.txt, lists/all_pairlevel.txt (without pairs that have
    only unsure tumours), lists/groups.csv (case_id, group = patient)
  --images (default <HOPE_ROOT>/processed/nnunet/exp011b_extra/): A/<pair>_0000 = later scan; B/ + <pair>_0001 =
    earlier scan aligned onto it (links)
Rerunning rewrites the tables, skips finished maps and adds missing links.

Other splits (EXP-012, 25 Dec 2026): --split train / val --pvpv-only --models B with their own --release and --images
make the same thing for training or validation pairs (the added training pairs and the clean validation pairs).

Usage: python -I make_extra_tests.py [--limit N]   (needs the stored alignments of these pairs: align_pairs.sh --sets
prior_not_outlined gone clean --splits test --store main prior_not_outlined gone clean)
"""
import argparse
import glob
import os
import sys

import numpy as np
import pandas as pd
import SimpleITK as sitk

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cv_tables  # noqa: E402
import label_tumours as LT  # noqa: E402
from make_pair_datasets import link  # noqa: E402
TYPES = {"prior_not_outlined": "appears", "gone": "gone", "clean": "clean"}
LCOLS = ["case_id", "lesion_id", "class", "inplane_max_diameter_mm", "size_stratum", "in_release"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--pairs", default=None)
    ap.add_argument("--aligned", default=None)
    ap.add_argument("--release", default=None)
    ap.add_argument("--images", default=None)
    ap.add_argument("--split", default="test", choices=["train", "val", "test"])
    ap.add_argument("--pvpv-only", action="store_true", help="only pairs with both scans portal-venous")
    ap.add_argument("--models", nargs="+", default=["A", "B"], choices=["A", "B"], help="which input folders to make")
    ap.add_argument("--limit", type=int, default=0, help="first N pairs of each type (tests)")
    a = ap.parse_args()
    P = a.project
    E = os.path.join(P, "outputs", "experiments")
    aligned = a.aligned or os.path.join(E, "EXP-011a", "aligned")
    rel = a.release or os.path.join(E, "EXP-011b", "extra_release")
    images = a.images or os.path.join(P, "processed", "nnunet", "exp011b_extra")
    pairs = pd.read_csv(a.pairs or os.path.join(E, "EXP-011a", "pairs", "pairs.csv"))
    if a.split != "test" and not (a.release and a.images):
        sys.exit("STOP: --split %s needs its own --release and --images" % a.split)
    pairs = pairs[(pairs.split == a.split) & pairs.set.isin(TYPES)].copy()
    if a.pvpv_only:
        pairs = pairs[(pairs.prior_phase == "portal_venous") & (pairs.current_phase == "portal_venous")]
    pairs["type"] = pairs.set.map(TYPES)
    if a.limit:
        pairs = pairs.groupby("type").head(a.limit)
    qc = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(aligned, "qc", "*.csv"))], ignore_index=True)
    qc = qc[qc.status == "ok"].drop_duplicates("pair_id", keep="last").set_index("pair_id")
    calls = LT.review_calls(aligned) if os.path.exists(os.path.join(aligned, "review_sheet.csv")) else {}
    has = pairs.pair_id.map(lambda p: p in qc.index and all(os.path.exists(os.path.join(aligned, p, x + ".nii.gz"))
                                                            for x in ("prior_on_current", "prior_instances_on_current")))
    print("%s pairs %d, aligned with stored files %d" % (a.split, len(pairs), int(has.sum())))
    use = pairs[has]
    call = use.pair_id.map(lambda p: calls.get(p, ""))
    flagged = use.pair_id.map(lambda p: isinstance(qc.flag[p], str) and bool(qc.flag[p]))
    bad = call.isin(["poor", "unusable"]) | (flagged & (call != "good"))
    print("left out for a doubtful alignment:", int(bad.sum()))
    use = use[~bad]
    les = {v: cv_tables.lesions(P, v) for v in sorted(set(use.version))}
    ignored = {"v1": {}, "v2": cv_tables.ignored_outlines(P)[0]}
    os.makedirs(os.path.join(rel, "lists"), exist_ok=True)
    trows, mrows = [], []
    for k, (_, pr) in enumerate(use.iterrows(), 1):
        d = os.path.join(rel, "cases", pr.pair_id)
        cur = os.path.join(P, "processed", "cancerverse_%s" % pr.version, "cases", pr.current_scan)
        label = "none"
        if pr["type"] == "appears":
            rows, prow = LT.label_pair(pr, qc.loc[pr.pair_id], calls.get(pr.pair_id, ""), P, aligned, d, les[pr.version],
                                       ignored[pr.version])
            label = prow["pair_label"]
            trows += [{"case_id": pr.pair_id, "lesion_id": r["tumour_id"],
                       "class": {"new": 1, "already there": 2, "unsure": 3}[r["label"]],
                       "inplane_max_diameter_mm": r["inplane_max_diameter_mm"], "size_stratum": r["size_stratum"],
                       "in_release": r["label"] != "unsure"} for r in rows]
        elif not os.path.exists(os.path.join(d, "lesion_label.nii.gz")):
            if os.path.exists(os.path.join(cur, "lesion_instances.nii.gz")):
                sys.exit("STOP: a gone / clean pair has an outlined later scan")
            ref = sitk.ReadImage(os.path.join(cur, "image.nii.gz"))
            os.makedirs(d, exist_ok=True)
            zero = np.zeros(ref.GetSize()[::-1], np.uint16)
            LT.save(zero, ref, os.path.join(d, "lesion_instances.nii.gz"))
            LT.save(zero.astype(np.uint8), ref, os.path.join(d, "lesion_label.nii.gz"))
        mrows.append({"case_id": pr.pair_id, "dataset": "CancerVerse_" + pr.version, "diagnosis": "NEW" if label == "new" else "CN",
                      "pair_label": label, "type": pr["type"], "patient": pr.patient, "split": pr.split, "version": pr.version,
                      "pvpv": pr.prior_phase == pr.current_phase == "portal_venous"})
        for model, nch in (("A", 1), ("B", 2)):
            if model not in a.models:
                continue
            os.makedirs(os.path.join(images, model), exist_ok=True)
            for c, src in enumerate([os.path.join(cur, "image.nii.gz"),
                                     os.path.join(aligned, pr.pair_id, "prior_on_current.nii.gz")][:nch]):
                link(src, os.path.join(images, model, "%s_%04d.nii.gz" % (pr.pair_id, c)))
        if k % 50 == 0:
            print("  %d / %d pairs" % (k, len(use)), flush=True)
    M = pd.DataFrame(mrows)
    T = pd.DataFrame(trows, columns=LCOLS)
    T.to_csv(os.path.join(rel, "lesions.csv"), index=False, lineterminator="\n")
    M.to_csv(os.path.join(rel, "manifest.csv"), index=False, lineterminator="\n")
    M[["case_id", "patient"]].rename(columns={"patient": "group"}).to_csv(os.path.join(rel, "lists", "groups.csv"), index=False,
                                                                       lineterminator="\n")
    lists = {"all": M, "all_pairlevel": M[M.pair_label != "unsure_only"]}
    for t in ("appears", "gone", "clean"):
        lists[t], lists[t + "_pvpv"] = M[M.type == t], M[(M.type == t) & M.pvpv]
    for name, m in lists.items():
        open(os.path.join(rel, "lists", name + ".txt"), "w").write("".join(i + "\n" for i in sorted(m.case_id)))
    print("extra %s release: " % a.split + ", ".join("%s %d" % (n, len(m)) for n, m in lists.items()))
    print("tumours in the appears pairs: new %d, unsure %d, already there %d (expected 0); patients %d" % (
        int((T["class"] == 1).sum()), int((T["class"] == 3).sum()), int((T["class"] == 2).sum()), M.patient.nunique()))


if __name__ == "__main__":
    main()
