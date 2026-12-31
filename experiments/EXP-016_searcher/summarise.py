#!/usr/bin/env python3
"""EXP-016: one table for every method, recurrence first. Reads the shared scorer's own tables (evaluation/scorer.py, strict view) of the
validation and test pairs and applies the scorer's metric code to the groups of round2/release/lists.

Groups: all pairs; recurrence (recurrence group, pairs with a new tumour); answer = "is it back?" (patients with liver cancer before
whose last scan is clean; yes = new tumour, no = clean); both (tumours on both dates); appears; clean; hcc.
Per method: FROC mean (all sizes, < 20 mm), new tumours found and false alarms per pair at the pass mark chosen on validation, local
and elsewhere (places.csv, at most 10 mm = local), AUROC of the pair score, right yes / right no (any mark above the pass mark = yes).
Differences: paired bootstrap over patients (evaluation/compare.py), every method against --against (default: the first one).
Input per run: <eval>/<run>/{pass_marks.json, cases_<split>.txt, score_<split>/, patient_<split>.csv} (made by evaluate.sh).
Output: --out/summary.md and results.csv. Counts and statistics only.
Usage: python -I summarise.py --eval <dir> --release <round2/release> --runs A B ... --names "text A" "text B" ... --out <dir>
"""
import argparse
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "evaluation"))
import compare as C  # noqa: E402
import scorer as S  # noqa: E402
LOCAL_MM = 10.0


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def ids(path):
    with open(path) as f:
        return [x.strip() for x in f if x.strip()]


def f3(x):
    return "–" if x is None or x != x else "%.3f" % x


def values(d):
    """froc_mean_all, froc_mean_lt20, patient_auroc: the same numbers as the scorer's metrics() (checked: --check), without its loops
    over every threshold, which take hours when a method writes many weak marks."""
    n = max(len(d), 1)
    c = [(s, st != "TP") for x in d for s, st in x["cands"] if st != "neutral"]
    fp = np.sort(np.array([s for s, f in c if f], float))[::-1]
    thr = np.unique(np.array([s for s, _ in c], float))[::-1]
    fp_at = np.searchsorted(-fp, -thr, side="right") / n
    out = {}
    for name, strata in (("froc_mean_all", S.GROUPS["all"]), ("froc_mean_lt20", S.GROUPS["<20"])):
        ls = [sc for x in d for st, sc in x["lesions"] if st in strata]
        det = np.sort(np.array([sc for sc in ls if sc is not None], float))
        sens = (len(det) - np.searchsorted(det, thr, side="left")) / len(ls) if ls else None
        row = [float(sens[fp_at <= q + 1e-12].max()) if (fp_at <= q + 1e-12).any() else 0.0 for q in S.FP_RATES] if ls else [np.nan]
        out[name] = float(np.mean(row))
    out["patient_auroc"] = S.auroc([x["patient"][0] for x in d], [x["patient"][1] for x in d])
    return out


def bootstrap(da, db, n, groups, seed=0):
    """As evaluation/compare.py paired_bootstrap: whole patients are drawn, the same ones for both methods."""
    rng, va, vb = np.random.default_rng(seed), values(da), values(db)
    order = sorted(set(groups))
    members = [[i for i, g in enumerate(groups) if g == u] for u in order]
    diff = {k: [] for k in va}
    for _ in range(n):
        idx = [i for j in rng.integers(0, len(members), len(members)) for i in members[j]]
        a, b = values([da[i] for i in idx]), values([db[i] for i in idx])
        for k in diff:
            diff[k].append(b[k] - a[k])
    return va, vb, {k: np.array(v, float) for k, v in diff.items()}


def load(folder, split, diag):
    """Per pair the scorer's lesions, candidates and pair score; and the score that found each tumour."""
    pair = {r["case_id"]: float(r["score"]) for r in read(os.path.join(folder, "patient_%s.csv" % split))}
    data = {c: {"lesions": [], "cands": [], "patient": (pair.get(c, 0.0), diag[c] not in S.NEGATIVE_DIAGNOSES)}
            for c in ids(os.path.join(folder, "cases_%s.txt" % split))}
    found = {}
    for r in read(os.path.join(folder, "score_%s" % split, "lesions.csv")):
        sc = float(r["matched_score"]) if r["matched_score"] not in ("", "None") else None
        data[r["case_id"]]["lesions"].append((r["stratum"], sc))
        found[(r["case_id"], r["lesion_id"])] = sc
    for r in read(os.path.join(folder, "score_%s" % split, "candidates.csv")):
        data[r["case_id"]]["cands"].append((float(r["score"]), r["status"]))
    return data, found


def point(cases, data, found, thr, place):
    """All numbers of one method on one group of pairs."""
    d = [data[c] for c in cases]
    v = values(d) if any(x["lesions"] for x in d) else {}
    inside = set(cases)
    k = [(key, sc is not None and sc >= thr) for key, sc in found.items() if key[0] in inside]
    fp = [sum(1 for s, st in x["cands"] if s >= thr and st.startswith("FP")) for x in d]
    yes = [any(s >= thr for s, _ in x["cands"]) for x in d]        # any mark a reader would be shown, also on an unsure tumour
    pos = [x["patient"][1] for x in d]
    out = {"pairs": len(d), "tumours": len(k), "found": sum(h for _, h in k), "fp_per_pair": float(np.mean(fp)),
           "pairs_with_fp": sum(f > 0 for f in fp), "froc_all": v.get("froc_mean_all"), "froc_lt20": v.get("froc_mean_lt20"),
           "auroc": v.get("patient_auroc"), "n_yes": sum(pos), "right_yes": sum(p and y for p, y in zip(pos, yes)),
           "n_no": len(pos) - sum(pos), "right_no": sum((not p) and (not y) for p, y in zip(pos, yes))}
    for name, near in (("local", True), ("elsewhere", False)):
        q = [h for key, h in k if key in place and (place[key] <= LOCAL_MM) == near]
        out[name], out[name + "_n"] = sum(q), len(q)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--eval", required=True)
    ap.add_argument("--release", required=True)
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--names", nargs="+")
    ap.add_argument("--against", help="the run every other one is compared with (default: the first)")
    ap.add_argument("--splits", nargs="+", default=["val", "test"])
    ap.add_argument("--bootstrap", type=int, default=2000)
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true", help="compare the fast numbers with the scorer's metrics() on the recurrence and answer groups")
    a = ap.parse_args()
    if a.names and len(a.names) != len(a.runs):
        sys.exit("STOP: one name per run")
    names = dict(zip(a.runs, a.names or a.runs))
    ref = a.against or a.runs[0]
    man = {r["case_id"]: r for r in read(os.path.join(a.release, "manifest.csv"))}
    diag = {c: r["diagnosis"] for c, r in man.items()}
    place = {(r["case_id"], r["lesion_id"]): float(r["mm"]) for r in read(os.path.join(a.release, "places.csv"))}
    os.makedirs(a.out, exist_ok=True)
    rows = []
    L = ["# Is the liver cancer back? All methods, same pairs, same rules (scorer %s, strict view)" % S.SCORER_VERSION, "",
         "Pass marks from validation. FROC mean = share of new tumours found, averaged over 1/8 to 8 false alarms per pair.", ""]
    for split in a.splits:
        D = {r: load(os.path.join(a.eval, r), split, diag) for r in a.runs}
        T = {}
        for r in a.runs:
            with open(os.path.join(a.eval, r, "pass_marks.json")) as f:
                T[r] = json.load(f)["lesion_threshold"]
        cases = sorted(D[ref][0])
        if any(sorted(D[r][0]) != cases or set(D[r][1]) != set(D[ref][1]) for r in a.runs):
            sys.exit("STOP: the runs were not scored on the same %s pairs / tumours" % split)
        G = {"all": cases}
        for g in ("recurrence", "answer", "both", "appears", "clean"):
            inside = set(ids(os.path.join(a.release, "lists", "%s_%s.txt" % (g, split))))
            G[g] = [c for c in cases if c in inside]
        G["hcc"] = [c for c in cases if man[c]["version"] == "v1"]
        G = {g: c for g, c in G.items() if c}
        R = {(r, g): point(c, *D[r], T[r], place) for r in a.runs for g, c in G.items()}
        if a.check:
            for r in a.runs:
                for g in ("recurrence", "answer"):
                    d = [D[r][0][x] for x in G.get(g, [])]
                    if d:
                        x, y = values(d), C.values(S.metrics(d))
                        if any(abs(x[k] - y[k]) > 1e-12 for k in x if x[k] == x[k]):
                            sys.exit("STOP: the fast numbers differ from the scorer's (%s, %s)" % (r, g))
            print("check: fast numbers equal the scorer's (%s)" % split)
        rows += [dict(split=split, run=r, name=names[r], group=g, **{k: ("" if x is None else x) for k, x in v.items()}) for (r, g), v in R.items()]
        L += ["## %s (%d pairs)" % ({"val": "Validation", "test": "Test"}[split], len(cases)), ""]
        if "answer" in G:
            q = R[(ref, "answer")]
            L += ["**Is it back?** %d pairs back, %d not back" % (q["n_yes"], q["n_no"]), "", "| Method | AUROC | Right yes | Right no |", "|---|---|---|---|"]
            for r in a.runs:
                v = R[(r, "answer")]
                L.append("| %s | %s | %d of %d | %d of %d |" % (names[r], f3(v["auroc"]), v["right_yes"], v["n_yes"], v["right_no"], v["n_no"]))
            L.append("")
        for g, text in (("answer", "Where? Liver cancer before and a clean last scan (main result since 31 Dec 2026)"), ("recurrence", "Where? Wider recurrence group (also pairs with an old tumour still visible)")):
            if g not in G:
                continue
            q = R[(ref, g)]
            L += ["**%s**, %d pairs, %d new tumours" % (text, q["pairs"], q["tumours"]), "",
                  "| Method | FROC mean | FROC mean < 20 mm | Found | Local | Elsewhere | False alarms per pair |", "|---|---|---|---|---|---|---|"]
            for r in a.runs:
                v = R[(r, g)]
                L.append("| %s | %s | %s | %d of %d | %d of %d | %d of %d | %.2f |" % (
                    names[r], f3(v["froc_all"]), f3(v["froc_lt20"]), v["found"], v["tumours"], v["local"], v["local_n"], v["elsewhere"],
                    v["elsewhere_n"], v["fp_per_pair"]))
            L.append("")
        L += ["**All new tumours and the other groups**", "",
              "| Method | Group | Pairs | FROC mean | FROC mean < 20 mm | Found | False alarms per pair | Pairs with a false alarm |", "|---|---|---|---|---|---|---|---|"]
        for r in a.runs:
            for g in ("all", "both", "appears", "clean", "hcc"):
                if g in G:
                    v = R[(r, g)]
                    L.append("| %s | %s | %d | %s | %s | %d of %d | %.2f | %d |" % (names[r], g, v["pairs"], f3(v["froc_all"]), f3(v["froc_lt20"]),
                                                                                 v["found"], v["tumours"], v["fp_per_pair"], v["pairs_with_fp"]))
        L.append("")
        if len(a.runs) > 1:
            L += ["**Differences to %s** (95 %% interval over patients)" % names[ref], "", "| Method | Group | Measure | Difference | 95 % interval |", "|---|---|---|---|---|"]
            for r in (x for x in a.runs if x != ref):
                for g, keys in (("recurrence", ("froc_mean_all", "froc_mean_lt20")), ("answer", ("froc_mean_all", "patient_auroc")),
                                ("all", ("froc_mean_all", "froc_mean_lt20", "patient_auroc"))):
                    if g not in G:
                        continue
                    va, vb, d = bootstrap([D[ref][0][x] for x in G[g]], [D[r][0][x] for x in G[g]], a.bootstrap, [man[x]["patient"] for x in G[g]])
                    for k in keys:
                        lo, hi = np.nanpercentile(d[k], [2.5, 97.5])
                        rows.append(dict(split=split, run=r, name=names[r], group=g, measure=k, against=ref, difference=vb[k] - va[k], low=lo, high=hi))
                        L.append("| %s | %s | %s | %+.3f | %+.3f to %+.3f |" % (names[r], g, k, vb[k] - va[k], lo, hi))
            L.append("")
    with open(os.path.join(a.out, "summary.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("split", "run", "name", "group"), k))
    with open(os.path.join(a.out, "results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("\n".join(L))


if __name__ == "__main__":
    main()
