#!/usr/bin/env python3
"""EXP-011a step 1: the list of follow-up pairs (earlier scan -> later scan of the same patient) from the standardised
CancerVerse scans. Tables only, no images (seconds on the login node).

Rules (decided by the data lead 14 Dec 2026, choices D1-D3 of docs/notes/2026-12-14_exp011a_pair_benchmark_plan.md):
  * usable scans: CancerVerse v1 manifest rows not excluded; CancerVerse v2 standardisation rows with status ok
    (qc/scans_b<B>_task_*.csv of each processed batch); v2 tumour counts from cv_tables.lesions (on the grid, minus the
    outlines ignored in that batch's review; provisional while a batch is not reviewed);
    scans without a date are left out.
  * D1: consecutive distinct dates of a patient. When a date has more than one scan, one is chosen: an outlined scan
    with a counted tumour first, then portal-venous, then late arterial, venous, early arterial, arterial,
    non-contrast, not recorded (then scan id); the number of scans on that date is recorded.
  * "with tumour" = outlined and at least one counted tumour (v1: class 1 on the 1 mm grid after the review; v2: class 1
    on the grid before the review).
  * set (one per pair):
      main                  both scans with tumour, both portal-venous (D2 main set)
      other_phase           both scans with tumour, not both portal-venous (D2 extra table)
      prior_not_outlined    later scan with tumour, earlier scan not outlined (D3: exploratory; an empty mask is not
                            proof of no tumour until the CancerVerse authors answer)
      prior_fragments_only  later scan with tumour, earlier scan outlined but without a counted tumour (exploratory)
      gone                  earlier scan with tumour, later scan's mask empty (test-only table of EXP-011b)
      clean                 both masks empty (test-only table of EXP-011b)
      not_used              the rest: later scan (or the earlier scan of an empty later one) outlined, but without a
                            counted tumour (only fragments / rejected outlines)
    An empty mask = reviewed by the CancerVerse radiologists, no liver tumour found (authors' answer + data lead,
    22 Dec 2026), so prior_not_outlined pairs are "tumour appears in a clean liver".
  * split = the patient's split (every pair of a patient in that patient's split; v1 and v2 patients are disjoint).
  * pair ids are stable: V1-NNNNN numbered within v1, V2B<B>-NNNNN within each v2 download batch (a patient's scans
    are all in one batch), in patient and date order, so adding v2 batches never renumbers earlier pairs (14 Dec ids kept).
Outputs (--out, default <HOPE_ROOT>/outputs/experiments/EXP-011a/pairs/): pairs.csv (pair_id, patient and scan ids: keep
on disk), summary.md (counts only; also copied to the card's results/ with --card).

Usage: python -I make_pairs.py [--project <HOPE_ROOT>] [--out <dir>] [--card <card folder>]
"""
import argparse
import glob
import os
import shutil

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
import sys  # noqa: E402
sys.path.insert(0, HERE)
import cv_tables  # noqa: E402
PHASE_ORDER = ["portal_venous", "arterial_late", "venous", "arterial_early", "arterial", "non-contrast", "not recorded", ""]
COLS = ["scan", "patient", "split", "date", "day", "phase", "outlined", "tumours", "version", "batch", "provisional"]


def load_v1(project):
    m = pd.read_csv(os.path.join(project, "processed", "cancerverse_v1", "manifest.csv"), dtype=str, keep_default_na=False)
    m = m[m.excluded != "True"]
    return pd.DataFrame({"scan": m.case_id, "patient": m.patient, "split": m.split, "date": m.date, "day": m.day,
                         "phase": m.phase, "outlined": m.outlined == "True",
                         "tumours": pd.to_numeric(m.n_tumours, errors="coerce").fillna(0).astype(int),
                         "version": "v1", "batch": "", "provisional": False})[COLS]


def load_v2(project):
    les = cv_tables.lesions(project, "v2")
    counted = les[les.in_release].groupby("case_id").size()
    prov = les.groupby("batch").provisional.first().to_dict() if len(les) else {}
    rows = []
    for f in sorted(glob.glob(os.path.join(project, "processed", "cancerverse_v2", "qc", "scans_b*_task_*.csv"))):
        t = pd.read_csv(f, dtype=str, keep_default_na=False)
        t = t[t.status == "ok"]
        b = os.path.basename(f).split("_")[1][1:]
        rows.append(pd.DataFrame({"scan": t.cv_id, "patient": t.patient, "split": t.split, "date": t.date, "day": t.day,
                                  "phase": t.phase, "outlined": t.outlined == "True",
                                  "tumours": t.cv_id.map(counted).fillna(0).astype(int),
                                  "version": "v2", "batch": b, "provisional": bool(prov.get(b, True))}))
    return pd.concat(rows)[COLS].drop_duplicates("scan") if rows else pd.DataFrame(columns=COLS)


def pick(g):
    """One scan for a date (see the module docstring)."""
    rank = g.assign(_t=~(g.outlined & (g.tumours > 0)),
                    _p=g.phase.map(lambda p: PHASE_ORDER.index(p) if p in PHASE_ORDER else len(PHASE_ORDER)))
    return rank.sort_values(["_t", "_p", "scan"]).iloc[0]


def make(scans):
    scans = scans[scans.day.str.len() > 0].copy()
    scans["dayf"] = scans.day.astype(float)
    out = []
    for patient, g in scans.groupby("patient", sort=True):
        dates = sorted(g.groupby("dayf"), key=lambda kv: kv[0])
        chosen = [(pick(d), len(d)) for _, d in dates]
        for (a, na), (b, nb) in zip(chosen[:-1], chosen[1:]):
            a_t, b_t = a.outlined and a.tumours > 0, b.outlined and b.tumours > 0
            if not b_t:
                s, note = "not_used", "later scan not outlined" if not b.outlined else "later scan without a counted tumour"
                if not b.outlined and (a_t or not a.outlined):
                    s = "gone" if a_t else "clean"
            elif a_t:
                s, note = ("main" if a.phase == b.phase == "portal_venous" else "other_phase"), ""
            elif not a.outlined:
                s, note = "prior_not_outlined", ""
            else:
                s, note = "prior_fragments_only", ""
            out.append({"version": b.version, "batch": b.batch, "patient": patient, "split": b.split, "set": s,
                        "prior_scan": a.scan, "current_scan": b.scan, "prior_day": int(a.dayf), "current_day": int(b.dayf),
                        "gap_days": int(b.dayf - a.dayf), "prior_phase": a.phase, "current_phase": b.phase,
                        "prior_outlined": a.outlined, "current_outlined": b.outlined, "prior_tumours": a.tumours,
                        "current_tumours": b.tumours, "scans_on_prior_date": na, "scans_on_current_date": nb,
                        "tumour_counts_provisional": bool(a.provisional or b.provisional), "note": note})
    p = pd.DataFrame(out)
    group = [v.upper() if v == "v1" else "V2B%s" % b for v, b in zip(p.version, p.batch)]
    count, ids = {}, []
    for g in group:                       # rows are in patient and date order; numbered within each group
        count[g] = count.get(g, 0) + 1
        ids.append("%s-%05d" % (g, count[g]))
    p.insert(0, "pair_id", ids)
    return p


def summary(p, scans):
    L = ["# EXP-011a: follow-up pairs (counts only)", "",
         "Consecutive distinct dates of a patient; sets and rules in make_pairs.py (choices D1-D3, 14 Dec 2026). "
         "v2 tumour counts are provisional until its outline review.", "",
         "| Version | Usable dated scans | Patients | Pairs | main | other_phase | prior_not_outlined | prior_fragments_only | gone | clean | not_used |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for v in sorted(set(p.version)):
        q = p[p.version == v]
        c = q.set.value_counts()
        n_s = int(((scans.version == v) & (scans.day.str.len() > 0)).sum())
        L.append("| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d |" % (
            v, n_s, scans[scans.version == v].patient.nunique(), len(q), c.get("main", 0), c.get("other_phase", 0),
            c.get("prior_not_outlined", 0), c.get("prior_fragments_only", 0),
            c.get("gone", 0), c.get("clean", 0), c.get("not_used", 0)))
    L += ["", "| Version | Set | Pairs | Patients | train / val / test pairs | Gap days median (IQR) | Tumours on the later scans |",
          "|---|---|---|---|---|---|---|"]
    for (v, s), q in p[p.set != "not_used"].groupby(["version", "set"]):
        sp = q.split.value_counts()
        L.append("| %s | %s | %d | %d | %d / %d / %d | %.0f (%.0f-%.0f) | %d |" % (
            v, s, len(q), q.patient.nunique(), sp.get("train", 0), sp.get("val", 0), sp.get("test", 0), q.gap_days.median(),
            q.gap_days.quantile(.25), q.gap_days.quantile(.75), q.current_tumours.sum()))
    op = p[p.set == "other_phase"]
    if len(op):
        L += ["", "Phase pairs in other_phase (earlier -> later): " + ", ".join(
            "%s -> %s %d" % (a, b, n) for (a, b), n in op.groupby(["prior_phase", "current_phase"]).size()
            .sort_values(ascending=False).head(8).items())]
    multi = int(((p.scans_on_prior_date > 1) | (p.scans_on_current_date > 1)).sum())
    L += ["", "Pairs where a date had more than one scan (one chosen by the rule): %d" % multi]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--out", default=None)
    ap.add_argument("--v2-batches", nargs="+", default=None, help="only these v2 download batches (EXP-011b round 1: 1 2 3)")
    ap.add_argument("--card", default=None, help="card folder: summary.md copied to results/EXP-011a_pairs_summary.md")
    a = ap.parse_args()
    out = a.out or os.path.join(a.project, "outputs", "experiments", "EXP-011a", "pairs")
    os.makedirs(out, exist_ok=True)
    scans = pd.concat([load_v1(a.project), load_v2(a.project)])
    if a.v2_batches:
        scans = scans[(scans.version == "v1") | scans.batch.isin(a.v2_batches)]
    if scans.scan.duplicated().any() or scans.groupby("patient").version.nunique().max() > 1:
        raise SystemExit("STOP: a scan or a patient appears twice (v1 and v2 must be disjoint)")
    if (scans.groupby("patient").split.nunique() > 1).any():
        raise SystemExit("STOP: a patient has scans in two splits")
    p = make(scans)
    part = os.path.join(out, "pairs.csv.part%d" % os.getpid())
    p.to_csv(part, index=False, lineterminator="\n")
    os.replace(part, os.path.join(out, "pairs.csv"))
    text = summary(p, scans)
    open(os.path.join(out, "summary.md"), "w").write(text)
    if a.card:
        os.makedirs(os.path.join(a.card, "results"), exist_ok=True)
        shutil.copyfile(os.path.join(out, "summary.md"), os.path.join(a.card, "results", "EXP-011a_pairs_summary.md"))
    print(text)


if __name__ == "__main__":
    main()
