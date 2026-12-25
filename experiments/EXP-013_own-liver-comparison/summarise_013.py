#!/usr/bin/env python3
"""EXP-013: one readable page per view from the shared scorer's outputs (made by evaluate.sh); counts and statistics only.

Tables: every method (found, missed, false alarms per case at its pass mark; FROC; AP); the small targets by what nnU-Net
did with them (found / scored too low / never marked) and how many of each the joined methods find at the SAME number of
false alarms per case as nnU-Net at its pass mark; the planned differences with their intervals (compare.py).
Usage: python -I summarise_013.py --view <folder> --name A_007b --partner EXP-007b --out summary.md
"""
import argparse
import csv
import json
import os

import numpy as np

NAMES = {"nnunet": "nnU-Net alone", "joined_full": "**nnU-Net + own-liver judge**", "joined_noown": "nnU-Net + judge without own liver",
         "rescored_full": "nnU-Net's marks re-scored only (no new spots)", "judge_full": "own-liver judge alone", "judge_noown": "judge alone, without own liver"}
PLAN = [("nnunet", "joined_full", "1. does the new method add to nnU-Net?"), ("joined_noown", "joined_full", "2. is it the own-liver comparison?"),
        ("rescored_full", "joined_full", "3. is it the new spots?"), ("nnunet", "rescored_full", "re-scoring alone"),
        ("judge_noown", "judge_full", "judge alone: with vs without own liver")]


def rows(p):
    return list(csv.DictReader(open(p)))


def num(x):
    return None if x in ("", "None") else float(x)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--view", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--partner", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    R = os.path.join(a.view, "outputs", "experiments")
    D = {}
    for m in NAMES:
        s = os.path.join(R, m, "score_dev")
        n = len([l for l in open(os.path.join(R, m, "dev_cases.txt")) if l.strip()])
        D[m] = {"les": {(r["case_id"], r["lesion_id"]): (num(r["matched_score"]), r["stratum"]) for r in rows(os.path.join(s, "lesions.csv"))},
                "fp": np.sort([float(r["score"]) for r in rows(os.path.join(s, "candidates.csv")) if r["status"] not in ("TP", "neutral")])[::-1],
                "thr": json.load(open(os.path.join(R, m, "pass_marks.json")))["lesion_threshold"], "m": rows(os.path.join(s, "metrics.csv"))[0], "n": n}
    small = lambda st: st in ("<10", "10-19")  # noqa: E731
    base = D["nnunet"]
    L = ["# EXP-013, view %s: partner %s, %d cases (development data only)" % (a.name, a.partner, base["n"]), "",
         "| Method | Found / targets | Missed (< 20 mm) | False alarms per case | FROC < 20 mm | Sensitivity < 20 mm at 0.5 / 1 / 2 false alarms per case | FROC all | AP |",
         "|---|---|---|---|---|---|---|---|"]
    for m, d in D.items():
        ok = [s is not None and s >= d["thr"] for s, _ in d["les"].values()]
        miss = sum(not o and small(st) for o, (_, st) in zip(ok, d["les"].values()))
        v = d["m"]
        L.append("| %s | %d / %d | %d (%d) | %.2f | %s | %s / %s / %s | %s | %s |" % (
            NAMES[m], sum(ok), len(ok), len(ok) - sum(ok), miss, (d["fp"] >= d["thr"]).sum() / d["n"], v["val_froc_mean_lt20"], v["val_sens_lt20_at_0.5fp"],
            v["val_sens_lt20_at_1fp"], v["val_sens_lt20_at_2fp"], v["val_froc_mean_all"], v["val_ap_all"]))
    L += ["", "At each method's own pass mark (best F1). FROC = mean sensitivity at 1/8 to 8 false alarms per case.", ""]
    rate = (base["fp"] >= base["thr"]).sum()
    state = {k: ("never marked" if s is None else "found" if s >= base["thr"] else "scored too low") for k, (s, st) in base["les"].items() if small(st)}
    L += ["## Small targets (< 20 mm) by what nnU-Net did with them, at the same number of false alarms (%.2f per case)" % (rate / base["n"]), "",
          "| Method | found by nnU-Net | scored too low | never marked | all small |", "|---|---|---|---|---|"]
    for m, d in D.items():
        t = d["thr"] if m == "nnunet" else (d["fp"][rate] if len(d["fp"]) > rate else -1.0)      # allow exactly as many false alarms
        hit = {k: d["les"][k][0] is not None and (d["les"][k][0] >= t if m == "nnunet" else d["les"][k][0] > t) for k in state}
        c = lambda g: "%d / %d" % (sum(hit[k] for k in state if g in (None, state[k])), sum(g in (None, state[k]) for k in state))  # noqa: E731
        L.append("| %s | %s | %s | %s | %s |" % (NAMES[m], c("found"), c("scored too low"), c("never marked"), c(None)))
    L += ["", "## Planned comparisons (bootstrap over patients)", "", "| Question | FROC < 20 mm, difference | 95 % interval | p | FROC all, difference | 95 % interval |", "|---|---|---|---|---|---|"]
    for x, y, q in PLAN:
        r = {c["metric"]: c for c in rows(os.path.join(a.view, "compare", "%s_vs_%s" % (x, y), "compare.csv"))}
        s, t = r["froc_mean_lt20"], r["froc_mean_all"]
        L.append("| %s | %+.3f | %+.3f to %+.3f | %.3f | %+.3f | %+.3f to %+.3f |" % (
            q, *[float(s[k]) for k in ("diff_b_minus_a", "ci_low", "ci_high", "p_bootstrap")], *[float(t[k]) for k in ("diff_b_minus_a", "ci_low", "ci_high")]))
    open(a.out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
