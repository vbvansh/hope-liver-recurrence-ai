#!/usr/bin/env python3
"""EXP-011b: one readable table of model A vs model B from the shared scorer's outputs (made by evaluate_011b.sh).

What: per view (strict / lenient / all tumours) and split, for both models at their own validation pass marks: targets,
found, missed (all and < 20 mm), false alarms per pair, share of pairs with at least one false alarm, FROC means, AP,
pair AUROC / sensitivity / specificity. For B - A: difference in found share and in false alarms per pair with a 95 %
interval from a bootstrap over patients (all pairs of a patient together). In the strict view, how many false alarms
sit on already-there tumours (= strict minus lenient false alarms). Counts come from the scorer's lesions.csv /
candidates.csv and are checked against its own recall and precision (stops on a mismatch).
Why: the scorer reports one model at a time; "gone" and "clean" pairs have no targets, so only false alarms matter there.

Outputs (--out): results.csv, summary.md (counts and statistics only, no ids).
Usage: python -I summarise_011b.py --views <eval/views> --runs EXP-011b-A EXP-011b-B --groups <groups.csv> ... --out <dir>
"""
import argparse
import csv
import json
import os
import sys

import numpy as np

NAMES = {"val": "validation, all pairs", "test": "TEST, main set", "testv1": "test, HCC patients (v1)",
         "testv2": "test, other cancers (v2)", "valpair": "validation, pair level", "testpair": "TEST, pair level",
         "appears": "extra test: tumour appears (clean before)", "gone": "extra test: tumour gone (clean now)",
         "clean": "extra test: clean -> clean", "appears_pvpv": "appears, both portal-venous",
         "gone_pvpv": "gone, both portal-venous", "clean_pvpv": "clean, both portal-venous",
         "extrapair": "extra test: all three types, pair level"}
VIEWS = {"strict": "Strict view (headline): targets = new tumours; a detection on an already-there tumour is a false alarm",
         "strict2": "Strict view, second pass mark (chosen on validation pairs that include clean scans)",
         "lenient": "Lenient view: targets = new tumours; detections on already-there tumours do not count",
         "all": "All tumours: new and already-there tumours are both targets (how good the detector is overall)"}


def rows_of(path):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return []
    return list(csv.DictReader(open(path)))


def load(base, split):
    cases = [l.strip() for l in open(os.path.join(base, split + "_cases.txt")) if l.strip()]
    if not cases:
        return None
    marks = json.load(open(os.path.join(base, "pass_marks.json")))
    s = os.path.join(base, "score_" + split)
    thr = marks["lesion_threshold"]
    per = {c: [0, 0, 0, 0, 0] for c in cases}   # targets, found, targets < 20, found < 20, false alarms
    for r in rows_of(os.path.join(s, "lesions.csv")):
        hit = r["matched_score"] not in ("", "None") and float(r["matched_score"]) >= thr
        small = r["stratum"] in ("<10", "10-19")
        p = per[r["case_id"]]
        p[0] += 1; p[1] += hit; p[2] += small; p[3] += small and hit
    for r in rows_of(os.path.join(s, "candidates.csv")):
        if r["status"] not in ("TP", "neutral") and float(r["score"]) >= thr:   # as the scorer: also a 2nd detection of a tumour
            per[r["case_id"]][4] += 1
    m = rows_of(os.path.join(s, "metrics.csv"))[0]
    a = np.array([per[c] for c in cases], float)
    n, f, fp = a[:, 0].sum(), a[:, 1].sum(), a[:, 4].sum()
    for name, mine in (("val_recall_at_thr", f / n if n else None), ("val_precision_at_thr", f / (f + fp) if f + fp else None)):
        if mine is not None and m[name] != "" and abs(float(m[name]) - mine) > 6e-4:
            sys.exit("STOP: %s of %s differs: scorer %s, this table %.4f" % (name, split, m[name], mine))
    return cases, a, m, marks


def boot(a, b, groups, n, seed=0):
    """B - A: found share and false alarms per pair, resampling patients."""
    if n < 1:
        return None
    g = {}
    for i, k in enumerate(groups):
        g.setdefault(k, []).append(i)
    idx = [np.array(v) for v in g.values()]
    a, b = (np.column_stack([x, x[:, 4] > 0]) for x in (a, b))   # + "pair has a false alarm"
    A = np.array([a[i].sum(0) for i in idx]); B = np.array([b[i].sum(0) for i in idx]); N = np.array([len(i) for i in idx], float)
    pick = np.random.default_rng(seed).integers(0, len(idx), (n, len(idx)))
    sa, sb, sn = A[pick].sum(1), B[pick].sum(1), N[pick].sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return {"found": (sb[:, 1] - sa[:, 1]) / sa[:, 0], "small": (sb[:, 3] - sa[:, 3]) / sa[:, 2], "fp": (sb[:, 4] - sa[:, 4]) / sn, "any": (sb[:, 5] - sa[:, 5]) / sn}


def ci(d):
    d = d[np.isfinite(d)]
    if not len(d):
        return ""
    return "%+.3f to %+.3f" % tuple(np.percentile(d, [2.5, 97.5]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--views", required=True)
    ap.add_argument("--runs", nargs=2, required=True, help="model A, model B")
    ap.add_argument("--groups", nargs="+", required=True)
    ap.add_argument("--title", default="EXP-011b: model A (later scan only) vs model B (later scan + aligned earlier scan)")
    ap.add_argument("--letters", nargs=2, default=["A", "B"], help="names of the two models in the tables")
    ap.add_argument("--out", required=True)
    ap.add_argument("--bootstrap", type=int, default=2000)
    a = ap.parse_args()
    grp = {}
    for f in a.groups:
        if os.path.exists(f):
            grp.update({r["case_id"]: r["group"] for r in csv.DictReader(open(f))})
    out, L = [], ["# " + a.title, "",
                  "All numbers from evaluation/scorer.py at each model's own pass marks, chosen on validation only. Intervals: "
                  "95 %%, bootstrap over patients (%d resamples). Difference = %s - %s." % (a.bootstrap, a.letters[1], a.letters[0]), ""]
    fps = {}
    for view, title in VIEWS.items():
        base = [os.path.join(a.views, view, "outputs", "experiments", r) for r in a.runs]
        if not all(os.path.isdir(b) for b in base):
            continue
        L += ["## " + title, "", "| Test set | Pairs | Targets (< 20 mm) | Model | Found | Missed (< 20 mm) | False alarms per pair | "
              "Pairs with a false alarm | FROC < 20 mm / all | AP | Pair AUROC | Pair sens. / spec. |", "|---|" + "---|" * 11]
        D = []
        for split, name in NAMES.items():
            if view == "all" and split.endswith("pair"):   # pair level = "any NEW tumour?", not for the all-tumours scores
                continue
            if not all(os.path.exists(os.path.join(b, split + "_cases.txt")) for b in base):
                continue
            x = [load(b, split) for b in base]
            if x[0] is None:
                continue
            if x[0][0] != x[1][0]:
                sys.exit("STOP: the two models were not scored on the same pairs (%s)" % split)
            for run, letter, (cases, v, m, marks) in zip(a.runs, a.letters, x):
                n, f, ns, fs, fp = v.sum(0)
                fps[(view, split, letter)] = fp
                g = lambda k: float(m[k]) if m[k] != "" else float("nan")  # noqa: E731
                r = {"view": view, "split": split, "model": letter, "run": run, "pairs": len(cases), "targets": int(n),
                     "targets_lt20": int(ns), "found": int(f), "missed": int(n - f), "missed_lt20": int(ns - fs),
                     "false_alarms": int(fp), "false_alarms_per_pair": round(fp / len(cases), 4),
                     "pairs_with_false_alarm": int((v[:, 4] > 0).sum()), "froc_mean_lt20": g("val_froc_mean_lt20"),
                     "froc_mean_all": g("val_froc_mean_all"), "ap_all": g("val_ap_all"), "pair_auroc": g("val_patient_auroc"),
                     "pair_sensitivity": g("val_patient_sensitivity"), "pair_specificity": g("val_patient_specificity"),
                     "lesion_pass_mark": marks["lesion_threshold"], "pair_pass_mark": marks["patient_threshold"]}
                out.append(r)
                t = lambda z: "—" if z != z else "%.3f" % z  # noqa: E731
                pl = split.endswith("pair")
                L.append("| %s | %d | %d (%d) | %s | %s | %s | %.2f | %d (%.0f %%) | %s / %s | %s | %s | %s |" % (
                    name if letter == a.letters[0] else "", len(cases), n, ns, letter, "%d (%.0f %%)" % (f, 100 * f / n) if n else "—",
                    "%d (%d)" % (n - f, ns - fs) if n else "—", fp / len(cases), r["pairs_with_false_alarm"],
                    100 * r["pairs_with_false_alarm"] / len(cases), t(r["froc_mean_lt20"]), t(r["froc_mean_all"]), t(r["ap_all"]),
                    t(r["pair_auroc"]) if pl else "", ("%s / %s" % (t(r["pair_sensitivity"]), t(r["pair_specificity"]))) if pl else ""))
            va, vb = x[0][1], x[1][1]
            d = boot(va, vb, [grp.get(c, c) for c in x[0][0]], a.bootstrap)
            if d:
                n = va[:, 0].sum(); ns = va[:, 2].sum()
                fa = [(v[:, 4] > 0).mean() for v in (va, vb)]
                D.append("| %s | %s | %s | %+.3f (%s) | %+.3f (%s) |" % (
                    name, "%+.3f (%s)" % ((vb[:, 1].sum() - va[:, 1].sum()) / n, ci(d["found"])) if n else "—",
                    "%+.3f (%s)" % ((vb[:, 3].sum() - va[:, 3].sum()) / ns, ci(d["small"])) if ns else "—",
                    (vb[:, 4].sum() - va[:, 4].sum()) / len(va), ci(d["fp"]), fa[1] - fa[0], ci(d["any"])))
        if D:
            L += ["", "Difference %s - %s (95 %% interval):" % (a.letters[1], a.letters[0]), "",
                  "| Test set | Share found | Share found, < 20 mm | False alarms per pair | Share of pairs with a false alarm |",
                  "|---|---|---|---|---|"] + D
        L.append("")
    old = [(s, l, fps[("strict", s, l)] - fps[("lenient", s, l)]) for s in ("val", "test") for l in a.letters
           if ("strict", s, l) in fps and ("lenient", s, l) in fps]
    if old:
        L += ["## False alarms that sit on already-there tumours (strict minus lenient)", "",
              "| Set | Model %s | Model %s |" % tuple(a.letters), "|---|---|---|"]
        for s in ("val", "test"):
            L.append("| %s | %d | %d |" % ((NAMES[s],) + tuple(int(v) for ss, l, v in old if ss == s)))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    open(os.path.join(a.out, "summary.md"), "w").write("\n".join(L) + "\n")
    print("summary: %d rows" % len(out))


if __name__ == "__main__":
    main()
