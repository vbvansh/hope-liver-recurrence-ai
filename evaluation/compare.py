#!/usr/bin/env python3
"""Paired comparison of experiments scored by the HOPE shared scorer, on the same patients.

What: for each pair of experiments and each split, (1) a paired bootstrap over patients: the same resampled patient
list is scored for both models with the scorer's own metric code (scorer.metrics: team rules, main mode), giving the
difference B - A with a 95 % interval and a two-sided bootstrap p-value, for FROC mean < 20 mm, sensitivity < 20 mm
at 1 FP per case, FROC mean of all lesions, AP and patient AUROC; (2) an exact McNemar test over lesions at each
model's own pass mark (pass_marks.json, chosen on validation): lesions found by one model and missed by the other,
for lesions < 20 mm and all lesions. Both models must have been scored on the same release lesions.

Why: single-model confidence intervals overlap even when one model is consistently better on the same patients; a
paired test is what the paper needs (the team's detector report uses McNemar the same way).

Inputs (per experiment, from experiments/nnunet_evaluate.sh): outputs/experiments/<EXP>/{<split>_cases.txt,
score_<split>/lesions.csv, score_<split>/candidates.csv, candidates_<split>/patient_scores.csv, pass_marks.json};
the release manifest for the patient labels.
Outputs (--out): compare.csv (one row per pair, split, metric), mcnemar.csv, summary.md (counts and statistics only).

Usage: python -I evaluation/compare.py --root <project> --exps EXP-001 EXP-002 EXP-003 --splits val test --out <dir>
       [--bootstrap 2000] [--release processed/v1]
"""
import argparse
import csv
import itertools
import json
import os
import sys
from math import comb

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scorer as S  # noqa: E402

METRICS = [("froc_mean_lt20", "FROC mean, lesions < 20 mm"), ("sens_lt20_at_1fp", "Sensitivity < 20 mm at 1 FP/case"),
           ("froc_mean_all", "FROC mean, all lesions"), ("ap_all", "AP, all lesions"), ("patient_auroc", "Patient AUROC")]


def load(root, exp, split, release):
    """Per case: lesions [(stratum, matched score)], cands [(score, status)], patient (score, positive); lesion keys."""
    o = os.path.join(root, "outputs", "experiments", exp)
    cases = [l.strip() for l in open(os.path.join(o, "%s_cases.txt" % split)) if l.strip()]
    diag = {r["case_id"]: r["diagnosis"] for r in csv.DictReader(open(os.path.join(release, "manifest.csv")))}
    les, cand = {c: [] for c in cases}, {c: [] for c in cases}
    found = {}
    for r in csv.DictReader(open(os.path.join(o, "score_%s" % split, "lesions.csv"))):
        sc = float(r["matched_score"]) if r["matched_score"] not in ("", "None") else None
        les[r["case_id"]].append((r["stratum"], sc))
        found[(r["case_id"], r["lesion_id"])] = (sc, r["stratum"])
    for r in csv.DictReader(open(os.path.join(o, "score_%s" % split, "candidates.csv"))):
        cand[r["case_id"]].append((float(r["score"]), r["status"]))
    ps = {r["case_id"]: float(r["score"]) for r in csv.DictReader(open(os.path.join(o, "candidates_%s" % split, "patient_scores.csv")))}
    data = [{"lesions": les[c], "cands": cand[c], "patient": (ps[c], diag.get(c, "") not in S.NEGATIVE_DIAGNOSES)} for c in cases]
    thr = json.load(open(os.path.join(o, "pass_marks.json")))["lesion_threshold"]
    return cases, data, found, thr


def values(m):
    f = m["main"]["froc"]
    return {"froc_mean_lt20": f["<20"]["froc_mean"], "sens_lt20_at_1fp": f["<20"][1], "froc_mean_all": f["all"]["froc_mean"],
            "ap_all": m["main"]["ap"], "patient_auroc": m["auroc"]}


def paired_bootstrap(da, db, n_boot, seed=0, groups=None):
    """Point values for A and B and the bootstrap distribution of B - A (same resampled patients). groups (one label
    per case, e.g. the patient of each EXP-011 pair): whole groups are resampled, so a patient with many pairs counts
    as one patient (since 18 Dec 2026; None = one case per patient, as before)."""
    va, vb = values(S.metrics(da)), values(S.metrics(db))
    rng = np.random.default_rng(seed)
    diffs = {k: [] for k, _ in METRICS}
    n = len(da)
    members = None
    if groups is not None:
        order = sorted(set(groups))
        members = [[i for i, g in enumerate(groups) if g == u] for u in order]
    for _ in range(n_boot):
        if members is None:
            idx = rng.integers(0, n, n)
        else:
            idx = [i for j in rng.integers(0, len(members), len(members)) for i in members[j]]
        a, b = values(S.metrics([da[i] for i in idx])), values(S.metrics([db[i] for i in idx]))
        for k, _ in METRICS:
            diffs[k].append(b[k] - a[k])
    return va, vb, {k: np.array(v, float) for k, v in diffs.items()}


def boot_p(d):
    d = d[~np.isnan(d)]
    if not len(d):
        return float("nan")
    return float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean())))


def mcnemar(b, c):
    """Exact two-sided McNemar p from the discordant counts b and c."""
    n = b + c
    if n == 0:
        return 1.0
    return float(min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", required=True)
    ap.add_argument("--exps", nargs="+", required=True)
    ap.add_argument("--splits", nargs="+", default=["val", "test"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--bootstrap", type=int, default=2000)
    ap.add_argument("--release", default=None)
    ap.add_argument("--groups", default=None, help="CSV case_id,group: resample whole groups (EXP-011: pairs of a patient)")
    args = ap.parse_args()
    gmap = None
    if args.groups:
        import csv as _csv
        gmap = {r["case_id"]: r["group"] for r in _csv.DictReader(open(args.groups))}
    release = args.release or os.path.join(args.root, "processed", "v1")
    os.makedirs(args.out, exist_ok=True)
    rows, mrows = [], []
    lines = ["# Paired comparison (scorer %s rules, main mode; bootstrap %d over patients)" % (S.SCORER_VERSION, args.bootstrap), ""]
    for split in args.splits:
        loaded = {e: load(args.root, e, split, release) for e in args.exps}
        for a, b in itertools.combinations(args.exps, 2):
            ca, da, fa, ta = loaded[a]
            cb, db, fb, tb = loaded[b]
            if ca != cb or set(fa) != set(fb):
                sys.exit("%s and %s were not scored on the same %s patients / lesions" % (a, b, split))
            va, vb, diffs = paired_bootstrap(da, db, args.bootstrap, groups=[gmap.get(c, c) for c in ca] if gmap else None)
            lines += ["## %s vs %s, %s (%d patients, %d lesions)" % (b, a, split, len(ca), len(fa)), "",
                      "| Metric | %s | %s | Difference (%s - %s) | 95 %% CI | p |" % (a, b, b, a), "|---|---|---|---|---|---|"]
            for k, name in METRICS:
                d = diffs[k]
                lo, hi = (np.nanpercentile(d, 2.5), np.nanpercentile(d, 97.5)) if np.isfinite(d).any() else (float("nan"),) * 2
                p = boot_p(d)
                rows.append({"split": split, "model_a": a, "model_b": b, "metric": k, "a": round(va[k], 4), "b": round(vb[k], 4),
                             "diff_b_minus_a": round(vb[k] - va[k], 4), "ci_low": round(lo, 4), "ci_high": round(hi, 4), "p_bootstrap": round(p, 4)})
                lines.append("| %s | %.3f | %.3f | %+.3f | %+.3f to %+.3f | %.3f |" % (name, va[k], vb[k], vb[k] - va[k], lo, hi, p))
            lines += ["", "Exact McNemar over lesions at each model's pass mark (%s %.4g, %s %.4g):" % (a, ta, b, tb), "",
                      "| Lesions | n | found by both | only %s | only %s | missed by both | p |" % (a, b), "|---|---|---|---|---|---|---|"]
            for gname, strata in (("< 20 mm", ("<10", "10-19")), ("all", None)):
                keys = [k for k in fa if strata is None or fa[k][1] in strata]
                fa_ok = {k: fa[k][0] is not None and fa[k][0] >= ta for k in keys}
                fb_ok = {k: fb[k][0] is not None and fb[k][0] >= tb for k in keys}
                both = sum(fa_ok[k] and fb_ok[k] for k in keys)
                only_a = sum(fa_ok[k] and not fb_ok[k] for k in keys)
                only_b = sum(fb_ok[k] and not fa_ok[k] for k in keys)
                none = len(keys) - both - only_a - only_b
                p = mcnemar(only_a, only_b)
                mrows.append({"split": split, "model_a": a, "model_b": b, "lesions": gname, "n": len(keys), "both": both,
                              "only_a": only_a, "only_b": only_b, "neither": none, "p_mcnemar": round(p, 4)})
                lines.append("| %s | %d | %d | %d | %d | %d | %.3f |" % (gname, len(keys), both, only_a, only_b, none, p))
            lines.append("")
    for name, data in (("compare.csv", rows), ("mcnemar.csv", mrows)):
        with open(os.path.join(args.out, name), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    lines.append("p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. "
                 "Several comparisons are made; read p-values near 0.05 with care.")
    with open(os.path.join(args.out, "summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
