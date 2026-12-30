#!/usr/bin/env python3
"""Which scan pairs look like a recurrence (cancer treated or gone, then a new tumour)? A subgroup for the evaluation.

CancerVerse has no treatment column, so two signs are used, both only up to the date of the pair's later scan:
  back     the earlier scan of the pair is clean, but the patient had a liver tumour on a scan before that
  treated  a report of the patient mentions liver surgery, ablation near a liver word, or TACE (words, not read by a person)
Group "recurrence" = back or treated.
Column "answer" = the question "has the liver cancer come back?" (data lead, 30 Dec 2026): only pairs whose earlier scan is clean and
whose patient had liver cancer before (tumour outlined on a scan before the earlier one, or treated); yes = new tumour on the later
scan, no = later scan clean; empty for every other pair. Used pairs only: portal-venous on both dates, reliable alignment, the four used types.
Test patients of batches 4-5 are included only with --with-closed (since 30 Dec 2026, 13:00, the normal case: one test set).
Output: --out (one row per used pair; patient ids inside, never in git); prints counts only.
Usage: python -I recurrence_group.py --project <HOPE_ROOT> --out <HOPE_ROOT>/outputs/experiments/round2/recurrence_group.csv
"""
import argparse
import os
import re

import pandas as pd

WORDS = {
    "surgery": r"hepatectom|(?:liver|hepatic)[\w ,-]{0,25}(?:resect|lobectom|segmentectom)|(?:resect\w*|lobectom\w*|segmentectom\w*)"
               r"[\w ,-]{0,25}(?:liver|hepatic)|post-?(?:operative|surgical)[\w ,-]{0,30}(?:liver|hepatic)|(?:liver|hepatic)[\w ,-]{0,30}"
               r"post-?(?:operative|surgical)|(?:liver|hepatic)[\w ,-]{0,20}surger",
    "ablation": r"(?:liver|hepat|segment)[^.]{0,80}(?:ablat|radiofrequency|microwave)|(?:ablat|radiofrequency|microwave)[^.]{0,80}(?:liver|hepat|segment)",
    "tace": r"\btace\b|chemo-?emboli|lipiodol|iodi[sz]ed oil|interventional (?:therapy|treatment|embol)"}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--with-closed", action="store_true", help="also the untouched test patients: only for the final test")
    a = ap.parse_args()
    R2 = os.path.join(a.project, "outputs", "experiments", "round2")
    pairs = pd.read_csv(os.path.join(R2, "pairs", "pairs.csv"), dtype=str, low_memory=False)
    if not a.with_closed:
        late = pairs.batch.fillna("").str[:1].isin(["4", "5"])
        pairs = pairs[~pairs.patient.isin(pairs[(pairs.split == "test") & late].patient)]
    meta = pd.read_csv(os.path.join(a.project, "data", "CancerVerse", "metadata", "CancerVerse_dataset_metadata.csv"), dtype=str, low_memory=False)
    text = meta.set_index("CancerVerse ID").report.fillna("")
    said = {k: text.str.contains(re.compile(v, re.I)).to_dict() for k, v in WORDS.items()}
    history = {}                                            # patient -> day -> (tumour outlined, scan)
    for r in pairs.itertuples():
        h = history.setdefault(r.patient, {})
        h[int(float(r.prior_day))] = (r.prior_outlined == "True", r.prior_scan)
        h[int(float(r.current_day))] = (r.current_outlined == "True", r.current_scan)
    lab = pd.read_csv(os.path.join(R2, "labels", "pairs.csv"), dtype={"pair_id": str})[["pair_id", "unreliable", "new"]]
    use = pairs.merge(lab, on="pair_id")
    use = use[(use.prior_phase == "portal_venous") & (use.current_phase == "portal_venous") & ~use.unreliable.astype(bool)
              & use.set.isin(["main", "prior_not_outlined", "gone", "clean"])]
    rows = []
    for r in use.itertuples():
        h = history[r.patient]
        before = any(o for d, (o, _) in h.items() if d < int(float(r.prior_day)))
        back = r.set == "prior_not_outlined" and before
        seen = [s for d, (_, s) in h.items() if d <= int(float(r.current_day))]
        w = {k: any(said[k].get(s, False) for s in seen) for k in WORDS}
        answer = ""
        if before or any(w.values()):
            answer = "no" if r.set == "clean" else "yes" if r.set == "prior_not_outlined" and r.new > 0 else ""
        rows.append(dict(pair_id=r.pair_id, patient=r.patient, split=r.split, set=r.set, new=r.new, back=back, **w,
                         recurrence=back or any(w.values()), answer=answer))
    T = pd.DataFrame(rows)
    T.to_csv(a.out, index=False, lineterminator="\n")
    N = T[T.new > 0]
    print("used pairs %d, with a new tumour %d" % (len(T), len(N)))
    for (sp, rec), g in N.groupby(["split", "recurrence"]):
        print("%-5s recurrence %-5s pairs %4d patients %4d new tumours %5d | clean scan before: pairs %3d, new tumours %4d" % (
            sp, rec, len(g), g.patient.nunique(), g.new.sum(), (g.set == "prior_not_outlined").sum(), g[g.set == "prior_not_outlined"].new.sum()))
    for (sp, an), g in T[T.answer != ""].groupby(["split", "answer"]):
        print("%-5s has the cancer come back: %-3s pairs %4d patients %4d" % (sp, an, len(g), g.patient.nunique()))


if __name__ == "__main__":
    main()
