#!/usr/bin/env python3
"""EXP-014, check before step 5: does model B + helper mark new tumours one scan early, compared with model B alone?

Validation pairs t1 -> t2 whose earlier scan t1 was scored (t0 -> t1). Reads measure.py's tables: model B alone (measure/, part
A) and model B + helper (measure_helper/, --helper) for the same pairs. A mark counts when it touches no outline of t1. Both
methods get a limit that lets the same number of such marks per scan through (0.5 / 1 / 2, and model B's own number at its pass
mark); share of t2's new tumours with such a mark within 3 mm; luck = the same number of random liver places. Difference with a
95 % interval over patients (limits kept fixed). Rule: card, section 8 (main: tumours < 20 mm at 1 mark per scan).
Output: --out (counts and statistics only). Usage: python -I helper_early.py --out <md> [--dir <EXP-014>] [--only-measured]
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))


def table(d, name):
    x = [pd.read_csv(f) for f in sorted(glob.glob(os.path.join(d, name + "_*.csv")))]
    return pd.concat([q for q in x if len(q)] or x[:1], ignore_index=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--dir", default=None)
    ap.add_argument("--helper-dir", default=None)
    ap.add_argument("--only-measured", action="store_true", help="tests: only the pairs the helper run has")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    E = os.path.join(a.project, "outputs", "experiments")
    d = a.dir or os.path.join(E, "EXP-014")
    D = {"B": os.path.join(d, "measure"), "H": a.helper_dir or os.path.join(d, "measure_helper")}
    P, T, M = ({k: table(v, n) for k, v in D.items()} for n in ("pairs", "tumours", "marks"))
    ok = {k: set(p[(p.split == "val") & (p.scored.astype(str) == "True") & (p.status == "ok")].pair_id) for k, p in P.items()}
    if (P["H"].status != "ok").any() or P["H"].pair_id.duplicated().any() or (ok["B"] != ok["H"] and not a.only_measured):
        sys.exit("STOP: helper run has %d good pairs, model B %d" % (len(ok["H"]), len(ok["B"])))
    use = ok["B"] & ok["H"]
    n = len(use)
    t = {k: v[v.pair_id.isin(use)].assign(s=lambda q: q.early_score.astype(float)).set_index(["pair_id", "tumour_id"]).sort_index() for k, v in T.items()}
    if not t["B"].index.equals(t["H"].index):
        sys.exit("STOP: the two runs have different new tumours")
    m = {k: v[v.pair_id.isin(use)] for k, v in M.items()}
    s = {k: np.sort(v[v.kind == "mark"].score.astype(float))[::-1] for k, v in m.items()}
    own = json.load(open(os.path.join(E, "EXP-011b", "eval", "views", "strict", "outputs", "experiments", "EXP-011b-B", "pass_marks.json")))["lesion_threshold"]
    small, pat = t["B"].stratum.isin(["<10", "10-19"]).to_numpy(), t["B"].patient.to_numpy()
    who = [np.flatnonzero(pat == p) for p in np.unique(pat)]
    rng = np.random.default_rng(0)
    draws = [np.concatenate([who[i] for i in rng.integers(0, len(who), len(who))]) for _ in range(2000)]
    L = ["# EXP-014: does model B + helper see new tumours one scan early? (validation, %d pairs, %d patients; counts only)" % (n, len(who)), "",
         "| Marks per earlier scan (on places without an outline) | New tumours | Luck | Model B alone | Model B + helper | Difference (95 % interval over patients) |", "|---|---|---|---|---|---|"]
    verdict = None
    for q, name in ((0.5, "0.5"), (1, "**1 (main)**"), (2, "2"), ((s["B"] >= own).sum() / n, "%.2f (model B's own pass mark)" % ((s["B"] >= own).sum() / n))):
        k = int(round(q * n)) if q == (s["B"] >= own).sum() / n else int(q * n)
        limit = {x: (v[k] if len(v) > k else 0.0) for x, v in s.items()}
        hit = {x: (t[x].s > limit[x]).to_numpy() for x in t}
        r = m["H"][m["H"].kind == "random"].groupby("pair_id").becomes_tumour.mean()
        luck = {}
        for w, sel in (("small", small), ("all", np.ones(len(small), bool))):
            top = m["H"][(m["H"].kind == "mark") & (m["H"].score.astype(float) > limit["H"])].groupby("pair_id").size()
            luck[w] = float((top.mul(r, fill_value=0)).sum() / max(1, len(small)))
            diff = [hit["H"][i][sel[i]].mean() - hit["B"][i][sel[i]].mean() for i in draws if sel[i].any()]
            lo, hi = np.percentile(diff, [2.5, 97.5])
            b, h = hit["B"][sel], hit["H"][sel]
            L.append("| %s | %s (%d) | %.1f %% | %d (%.1f %%) | %d (%.1f %%) | %+.1f points (%+.1f to %+.1f) |" % (
                name, "< 20 mm" if w == "small" else "all sizes", sel.sum(), 100 * luck[w], b.sum(), 100 * b.mean(), h.sum(), 100 * h.mean(), 100 * (h.mean() - b.mean()), 100 * lo, 100 * hi))
            if q == 1 and w == "small":
                verdict = (h.mean() - luck[w] >= 0.04 and lo > 0, 100 * (h.mean() - luck[w]), 100 * lo)
    L += ["", "Rule (written before the measurement): helper at least 4 points above luck (%.1f) and lower end of the difference above 0 (%+.1f): **%s**." % (
        verdict[1], verdict[2], "met: no training needed" if verdict[0] else "not met")]
    open(a.out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
