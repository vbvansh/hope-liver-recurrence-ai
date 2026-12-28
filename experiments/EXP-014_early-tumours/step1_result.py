#!/usr/bin/env python3
"""EXP-014 part B, step 1, result: do the judges' scores rank the places the blinded reader called "tumour" above the rest?

Joins the scores of judge_places.py (both judges) with the reader's answers. Per score (darkness for comparison): AUROC of
"called tumour" against all other places (the rule: lower end of the 95 % interval, bootstrap over patients, above 0.5), the
same among the early places only, and early against healthy places. Then the limit for picking (step 3): the lowest score at
which at least 60 % of the early places above it were called tumour (at least 6 places above it), rounded DOWN to 4 digits so that no place is lost.
Output: step1.md (counts and statistics only). Usage: python -I step1_result.py --a <csv> --b <csv> --answers <csv> --out <md>
"""
import argparse

import numpy as np
import pandas as pd


def auroc(y, s):
    p, n = s[y], s[~y]
    return ((p[:, None] > n[None]).mean() + 0.5 * (p[:, None] == n[None]).mean()) if len(p) and len(n) else np.nan


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for x in ("--a", "--b", "--answers", "--out"):
        ap.add_argument(x, required=True)
    a = ap.parse_args()
    d = pd.read_csv(a.a).merge(pd.read_csv(a.b)[["number", "judge_B"]], on="number")
    d = d.merge(pd.read_csv(a.answers, dtype={"answer": str})[["number", "answer"]], on="number")
    d["darkness"] = -d.dark_before
    y, early = (d.answer.str.strip() == "1").to_numpy(), (d.group == "early").to_numpy()
    groups = [g.to_numpy() for g in d.reset_index(drop=True).groupby("patient").groups.values()]
    rng = np.random.default_rng(0)
    draws = [np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))]) for _ in range(2000)]
    L = ["# EXP-014 part B, step 1: can a judge pick the early places by shape? (%d places, %d patients, validation; counts only)" % (len(d), len(groups)), "",
         "| Score | \"Tumour\" (%d) against all others (%d) | Rule: lower end above 0.5 | Among the early places (%d against %d) | Early against healthy (%d against %d) |" % (
             y.sum(), (~y).sum(), (y & early).sum(), (~y & early).sum(), early.sum(), (~early).sum()), "|---|---|---|---|---|"]
    for c, name in (("judge_B", "**Judge of paper B (main)**"), ("judge_A", "Judges of paper A (never saw CancerVerse)"), ("darkness", "darkness only")):
        s = d[c].to_numpy()

        def ci(lab, use):
            b = [auroc(lab[i][use[i]], s[i][use[i]]) for i in draws]
            return auroc(lab[use], s[use]), *np.nanpercentile(b, [2.5, 97.5])
        every = np.ones(len(d), bool)
        m = ci(y, every)
        L.append("| %s | %.2f (%.2f to %.2f) | %s | %.2f (%.2f to %.2f) | %.2f (%.2f to %.2f) |" % (name, *m, "yes" if m[1] > 0.5 else "no", *ci(y, early), *ci(early, every)))
    L += ["", "Picking limit: the lowest score with at least 60 % of the early places above it called tumour (at least 6 places).", "",
          "| Score | Limit | Early places above it | called tumour | healthy places above it | of all %d \"tumour\" places kept |" % y.sum(), "|---|---|---|---|---|---|"]
    for c, name in (("judge_B", "Judge of paper B"), ("judge_A", "Judges of paper A"), ("darkness", "darkness only")):
        s, best = d[c].to_numpy(), None
        for t in np.sort(s[early]):
            up = early & (s >= t)
            if up.sum() >= 6 and y[up].mean() >= 0.6:
                best = t
                break
        if best is None:
            L.append("| %s | none reaches 60 %% | | | | |" % name)
        else:
            up = early & (s >= best)
            L.append("| %s | %.4f | %d of %d | %d (%.0f %%) | %d of %d | %d |" % (name, np.floor(best * 1e4) / 1e4, up.sum(), early.sum(), y[up].sum(), 100 * y[up].mean(), (~early & (s >= best)).sum(), (~early).sum(), y[up].sum()))
    open(a.out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
