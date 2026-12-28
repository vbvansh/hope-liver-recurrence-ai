#!/usr/bin/env python3
"""EXP-013 test check: one page with the answer by the rule fixed before the test (card section 8); counts and statistics only.

For every view (paper A main, paper A with the 4-phase partner, paper B main pairs): the main measure (FROC mean of the
targets < 20 mm, joined - nnU-Net alone, 95 % interval over patients from evaluation/compare.py) and "confirmed" = interval
above 0; next to it all targets, AP, the numbers at the pass marks frozen on the development data, and the small targets
found at 0.5 / 1 / 2 false alarms per case, all of them and those nnU-Net never marks. Counts come from the scorer's
tables and must agree with its own sensitivities (stops otherwise).
Usage: python -I summarise_test.py --views <name>=<folder with outputs/experiments and compare/> ... --out <file>
       [--split test]   (--split dev on the development views repeats the card's table: the test of this script)
"""
import argparse
import csv
import json
import os
import sys

import numpy as np

TITLE = {"A_007b": "Paper A (main): nnU-Net portal-venous, EXP-007b", "A_007a": "Paper A, second table: nnU-Net 4 phases, EXP-007a",
         "B": "Paper B (main): model B, new tumours, strict view"}
RATES = (0.5, 1, 2)


def rows(p):
    return list(csv.DictReader(open(p)))


def method(base, split):
    s = os.path.join(base, "score_" + split)
    n = sum(bool(l.strip()) for l in open(os.path.join(base, split + "_cases.txt")))
    les = {(r["case_id"], r["lesion_id"]): (None if r["matched_score"] in ("", "None") else float(r["matched_score"]), r["stratum"] in ("<10", "10-19"))
           for r in rows(os.path.join(s, "lesions.csv"))}
    fp = sorted((float(r["score"]) for r in rows(os.path.join(s, "candidates.csv")) if r["status"] not in ("TP", "neutral")), reverse=True)
    m, thr = rows(os.path.join(s, "metrics.csv"))[0], json.load(open(os.path.join(base, "pass_marks.json")))["lesion_threshold"]
    small = sum(v[1] for v in les.values())
    found = {}
    for q in RATES:                                # the strictest limit that lets at most q x n false alarms through
        k = int(q * n)
        limit = fp[k] if len(fp) > k else -1.0
        found[q] = {i for i, (v, sm) in les.items() if sm and v is not None and v > limit}
        if abs(len(found[q]) / small - float(m["val_sens_lt20_at_%sfp" % q])) > 6e-4:
            sys.exit("STOP: the counts differ from the scorer's sensitivity at %s false alarms" % q)
    hit = [v is not None and v >= thr for v, _ in les.values()]
    return {"n": n, "les": les, "m": m, "found": found, "hit": sum(hit), "missed_small": sum(sm and not h for h, (_, sm) in zip(hit, les.values())),
            "fp": sum(x >= thr for x in fp) / n, "small": small}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--views", nargs="+", required=True)
    ap.add_argument("--split", default="test")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    top, detail = [], []
    for view in a.views:
        name, d = view.split("=", 1)
        x, y = (method(os.path.join(d, "outputs", "experiments", m), a.split) for m in ("nnunet", "joined_noown"))
        if set(x["les"]) != set(y["les"]):
            sys.exit("STOP: the two methods were not scored on the same targets (%s)" % name)
        c = {r["metric"]: r for r in rows(os.path.join(d, "compare", "compare.csv")) if r["split"] == a.split}
        s = c["froc_mean_lt20"]
        rule = "second table, no rule" if name == "A_007a" else "**yes**" if float(s["ci_low"]) > 0 else "**no**"
        f = lambda r: "%+.3f (%+.3f to %+.3f)" % tuple(float(r[k]) for k in ("diff_b_minus_a", "ci_low", "ci_high"))  # noqa: E731
        top.append("| %s | %d | %d | %.3f | %.3f | **%s** | %s |" % (TITLE.get(name, name), x["n"], x["small"], float(s["a"]), float(s["b"]), f(s), rule))
        never = {i for i, (v, sm) in x["les"].items() if sm and v is None}
        t = len(x["les"])
        detail += ["", "## " + TITLE.get(name, name), "", "| | nnU-Net alone | nnU-Net + finder and judge |", "|---|---|---|"]
        line = lambda text, g: detail.append("| %s | %s | %s |" % (text, g(x), g(y)))  # noqa: E731
        line("All targets: FROC mean", lambda q: "%.3f" % float(q["m"]["val_froc_mean_all"]))
        line("All targets: AP", lambda q: "%.3f" % float(q["m"]["val_ap_all"]))
        for r in RATES:
            line("Small targets found at %s false alarm(s) per case, of %d" % (r, x["small"]), lambda q: "%d" % len(q["found"][r]))
        for r in RATES:
            line("... of the %d small ones nnU-Net never marks, at %s" % (len(never), r), lambda q: "%d" % len(q["found"][r] & never))
        line("At the frozen pass mark: found, of %d" % t, lambda q: "%d" % q["hit"])
        line("... missed (< 20 mm)", lambda q: "%d (%d)" % (t - q["hit"], q["missed_small"]))
        line("... false alarms per case", lambda q: "%.2f" % q["fp"])
        detail += ["", "Difference, all targets: FROC mean %s, AP %s." % (f(c["froc_mean_all"]), f(c["ap_all"]))]
    L = ["# EXP-013 %s check: does the finder + judge (without own liver) add to nnU-Net?" % a.split, "",
         "Rule fixed before the test: confirmed when the 95 % interval of the main measure (FROC mean, targets < 20 mm, joined - nnU-Net alone) lies above 0.", "",
         "| Paper | Cases | Small targets | nnU-Net alone | + finder and judge | Difference (95 % interval over patients) | Confirmed? |",
         "|---|---|---|---|---|---|---|"] + top + detail
    open(a.out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
