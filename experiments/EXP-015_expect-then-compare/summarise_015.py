#!/usr/bin/env python3
"""EXP-015: one page with the answers by the rules written before the training (card section 5); validation, counts only.

Question 1 (does surprise exist?): finder's spots of the validation pairs. For each new tumour < 20 mm its best spot against
all spots on nothing: AUROC of the mean darkness-surprise in the spot's ball, against (a) the plain difference later - earlier
and (b) the predictor that never sees the earlier scan. Intervals: bootstrap over patients.
Question 2 (does it add to the best method?): FROC mean of the new tumours < 20 mm, mean of the three expect judges minus mean
of the three compare judges, each joined with model B; the same resampled patients for all six. Scores from the shared scorer.
Usage: python -I summarise_015.py --root <outputs/EXP-015> --experiments <outputs/experiments> --views main clean --methods ... --alone <folder> --spots <folder>
       --groups <csv> --out <md>
"""
import argparse
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "evaluation"))
import compare as C  # noqa: E402
import scorer as S  # noqa: E402
NAMES = {"nnunet": "model B alone", "old": "model B + EXP-013's helper (best so far)"}


def auroc(p, n):
    if not len(p) or not len(n):
        return float("nan")
    v = np.concatenate([p, n])
    _, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
    rank = (np.cumsum(cnt) - (cnt - 1) / 2)[inv]
    return (rank[: len(p)].sum() - len(p) * (len(p) + 1) / 2) / (len(p) * len(n))


def ci(v):
    v = np.array(v, float)
    v = v[np.isfinite(v)]
    return "%+.3f to %+.3f" % tuple(np.percentile(v, [2.5, 97.5]))


def alone(folder, spots, pat, n_boot):
    """Per patient: scores (surprise, surprise without earlier scan, plain difference) of new small tumours and of empty spots."""
    P = {}
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".npy"):
            continue
        z, a = np.load(os.path.join(spots, f[:-4] + ".npz")), np.load(os.path.join(folder, f))
        code, tum = z["spot_answer"][:len(a), 0], z["spot_answer"][:len(a), 1]
        size = {int(t[3]): (3 * t[5] / 4 / np.pi) ** (1 / 3) for t in z["tumours"] if t[4] == 1}
        e = P.setdefault(pat[f[:-4]], ([], [], []))
        for i in {int(t) for t in tum[code == 1] if size.get(int(t), 99) < 10}:
            e[0].append(a[(tum == i) & (code == 1)].max(0))
        e[1].append(a[code == 0]); e[2].append(a[code == 2])
    who = list(P)
    get = lambda idx, k: (lambda x: np.concatenate(x) if x else np.zeros((0, 3)))([np.atleast_2d(q) for i in idx for q in P[who[i]][k] if len(q)])  # noqa: E731
    val = lambda idx, k=1: [auroc(get(idx, 0)[:, j], get(idx, k)[:, j]) for j in range(3)]  # noqa: E731
    every, rng = range(len(who)), np.random.default_rng(0)
    v, w = val(every), val(every, 2)
    b = np.array([val(rng.integers(0, len(who), len(who))) for _ in range(n_boot)])
    n = [len(get(every, k)) for k in range(3)]
    L = ["## Question 1: is a new tumour a surprise? (%d new tumours < 20 mm, %d spots on nothing, %d on old tumours, %d patients)" % (n[0], n[1], n[2], len(who)), "",
         "| Score of a spot | New tumour against nothing, AUROC (95 %) | New against old tumour |", "|---|---|---|"]
    for j, t in enumerate(("**surprise: real - expected**", "surprise without the earlier scan", "plain difference: later - earlier scan")):
        L.append("| %s | %.3f (%.3f to %.3f) | %.3f |" % (t, v[j], *np.nanpercentile(b[:, j], [2.5, 97.5]), w[j]))
    d1, d2 = b[:, 0] - b[:, 2], b[:, 0] - b[:, 1]
    ok = np.nanpercentile(d1, 2.5) > 0 and np.nanpercentile(d2, 2.5) > 0
    L += ["", "Surprise - plain difference: %+.3f (%s). Surprise - surprise without the earlier scan: %+.3f (%s)." % (v[0] - v[2], ci(d1), v[0] - v[1], ci(d2)), "",
          "**Rule 1 (both intervals above 0): %s.**" % ("met" if ok else "not met"), ""]
    return L


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", required=True)
    ap.add_argument("--experiments", required=True, help="<HOPE_ROOT>/outputs/experiments (releases of the pairs)")
    ap.add_argument("--views", nargs="+", required=True)
    ap.add_argument("--methods", nargs="+", required=True)
    ap.add_argument("--alone", required=True)
    ap.add_argument("--spots", required=True)
    ap.add_argument("--groups", required=True)
    ap.add_argument("--bootstrap", type=int, default=2000)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pat = {r["case_id"]: r["group"] for r in csv.DictReader(open(a.groups))}
    L = ["# EXP-015: expect, then compare (validation pairs only; counts and statistics only)", ""] + alone(a.alone, a.spots, pat, min(a.bootstrap, 1000))
    for view in a.views:
        root = os.path.join(a.root, view)
        D, rel = {}, {"main": ("EXP-011b", "pair_release"), "clean": ("EXP-012", "val_all")}[view]
        rel = os.path.join(a.experiments, *rel)
        for m in ["nnunet"] + a.methods:
            cases, data, found, thr = C.load(root, m, "dev", rel)
            D[m] = (cases, data, thr)
        cases = D["nnunet"][0]
        if any(d[0] != cases for d in D.values()):
            sys.exit("STOP: the methods were not scored on the same pairs")
        g = [pat[c] for c in cases]
        who = [[i for i, q in enumerate(g) if q == u] for u in sorted(set(g))]
        f = lambda m, idx: C.values(S.metrics([D[m][1][i] for i in idx]))  # noqa: E731
        full = {m: f(m, range(len(cases))) for m in D}
        L += ["## %s: %d pairs, %d patients" % ("Question 2, main view" if view == "main" else "With the clean pairs (shown only)", len(cases), len(who)), "",
              "| Method | FROC < 20 mm | FROC all | Sensitivity < 20 mm at 1 false alarm per pair | Pairs without a new tumour with a false alarm |", "|---|---|---|---|---|"]
        for m in D:
            empty = [d for d in D[m][1] if not d["lesions"]]
            bad = sum(any(s >= D[m][2] and t not in ("TP", "neutral") for s, t in d["cands"]) for d in empty)
            t = NAMES.get(m, "model B + %s judge, seed %s" % ("expect" if m[0] == "e" else "compare", m[1:]))
            L.append("| %s | %.4f | %.4f | %.3f | %d of %d |" % (t, full[m]["froc_mean_lt20"], full[m]["froc_mean_all"], full[m]["sens_lt20_at_1fp"], bad, len(empty)))
        e, c = [m for m in a.methods if m[0] == "e"], [m for m in a.methods if m[0] == "c"]
        rng, B = np.random.default_rng(0), []
        for _ in range(a.bootstrap):
            idx = [i for j in rng.integers(0, len(who), len(who)) for i in who[j]]
            B.append({m: f(m, idx)["froc_mean_lt20"] for m in D})
        dif = lambda q, x, y: np.mean([q[m] for m in x]) - np.mean([q[m] for m in y])  # noqa: E731
        now = {m: full[m]["froc_mean_lt20"] for m in D}
        L += ["", "| Difference, FROC < 20 mm | Value | 95 % interval over patients |", "|---|---|---|"]
        rows = [("**expect - compare (mean of the seeds): the rule**", e, c), ("expect - model B alone", e, ["nnunet"])] + ([("expect - best method so far", e, ["old"])] if "old" in D else [])
        for t, x, y in rows:
            L.append("| %s | %+.4f | %s |" % (t, dif(now, x, y), ci([dif(q, x, y) for q in B])))
        if view == "main":
            low = np.percentile([dif(q, e, c) for q in B], 2.5)
            L += ["", "**Rule 2 (interval of expect - compare above 0): %s.**" % ("met" if low > 0 else "not met")]
        L.append("")
    open(a.out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
