#!/usr/bin/env python3
"""More patients with a recurrence (data lead, 31 Dec 2026: "first focus on the data part"): the "is the cancer back?" pairs of EVERY
contrast phase that round 2 does not use yet, and the alignments they need.

Definition of recurrence (final, 31 Dec 2026): liver cancer before + last scan clean + new tumour today (yes) or still clean (no).
Extra pair = such a pair in pairs.csv that is not used in recurrence_group.csv (mostly because one scan is not portal-venous).
Writes round2/pairs/pairs_extra.csv: the extra pairs (column why = extra) and the links of the same patients' earlier dates that have no
alignment yet and are needed for the memory map (why = history). pairs_extra_label.csv = the extra pairs only (for the labels). Same columns as pairs.csv, so align_pairs.py and label_tumours.py read it.
Whether an extra pair can be used is decided later by the same rules as in round 2 (alignment check, rule D4).
Usage: python -I extra_recurrence_pairs.py --project <HOPE_ROOT>        prints counts only; patient ids stay in the file
"""
import argparse
import os
import re
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from recurrence_group import WORDS  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", required=True)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    R2 = os.path.join(a.project, "outputs", "experiments", "round2")
    aligned = os.path.join(a.project, "outputs", "experiments", "EXP-011a", "aligned")
    pairs = pd.read_csv(os.path.join(R2, "pairs", "pairs.csv"), dtype=str, low_memory=False)
    group = pd.read_csv(os.path.join(R2, "recurrence_group.csv"), dtype=str)
    used = set(group[group.answer.isin(["yes", "no"])].pair_id)
    meta = pd.read_csv(os.path.join(a.project, "data", "CancerVerse", "metadata", "CancerVerse_dataset_metadata.csv"), dtype=str, low_memory=False)
    said = meta.set_index("CancerVerse ID").report.fillna("").str.contains(re.compile("|".join(WORDS.values()), re.I)).to_dict()
    history = {}                                                    # patient -> day -> (tumour outlined on any scan, scans)
    for r in pairs.itertuples():
        h = history.setdefault(r.patient, {})
        for day, outlined, scan in ((r.prior_day, r.prior_outlined, r.prior_scan), (r.current_day, r.current_outlined, r.current_scan)):
            o, s = h.get(int(float(day)), (False, set()))
            h[int(float(day))] = (o or outlined == "True", s | {scan})
    keep, rows = {}, []
    for r in pairs.itertuples():
        h, last, today = history[r.patient], int(float(r.prior_day)), int(float(r.current_day))
        if r.pair_id in used or h[last][0]:
            continue
        before = any(o for d, (o, _) in h.items() if d < last)
        treated = any(said.get(s, False) for d, (_, scans) in h.items() if d <= today for s in scans)
        if before or treated:
            keep[r.pair_id] = "extra"
            rows.append((r.split, "yes" if h[today][0] else "no", r.patient, r.prior_phase + " > " + r.current_phase))
    first = pairs[pairs.pair_id.isin(keep)].assign(day=lambda t: t.prior_day.astype(float)).groupby("patient").day.max().to_dict()
    for r in pairs.itertuples():                                    # the earlier links of the same patients
        if r.pair_id not in keep and r.patient in first and float(r.current_day) <= first[r.patient] and not os.path.exists(os.path.join(aligned, r.pair_id, "bspline.txt")):
            keep[r.pair_id] = "history"
    out = pairs[pairs.pair_id.isin(keep)].copy()
    out["why"] = out.pair_id.map(keep)
    out.to_csv(a.out or os.path.join(R2, "pairs", "pairs_extra.csv"), index=False, lineterminator="\n")
    if not a.out:                                                   # only the extra pairs get labels, the history links just an alignment
        out[out.why == "extra"].to_csv(os.path.join(R2, "pairs", "pairs_extra_label.csv"), index=False, lineterminator="\n")
    T = pd.DataFrame(rows, columns=["split", "answer", "patient", "phases"])
    for (s, x), g in T.groupby(["split", "answer"]):
        print("%-5s back: %-3s extra pairs %3d, patients %3d" % (s, x, len(g), g.patient.nunique()))
    todo = [p for p in keep if not os.path.exists(os.path.join(aligned, p, "prior_on_current.nii.gz"))]
    print("extra pairs %d, links of the history %d; still to align %d" % (sum(v == "extra" for v in keep.values()), sum(v == "history" for v in keep.values()), len(todo)))
    print("sets:", out.set.value_counts().to_dict() if hasattr(out.set, "value_counts") else out["set"].value_counts().to_dict())
    print("most frequent phases:", T.phases.value_counts().head(5).to_dict())


if __name__ == "__main__":
    main()
