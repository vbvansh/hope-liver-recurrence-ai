#!/usr/bin/env python3
"""EXP-014 part A, step 2: one page from measure.py's tables (counts and statistics only, no ids).

1. New tumours (< 20 mm, both scans portal-venous): share already dark at the same place on the earlier scan. "Dark" =
   darker than 95 % of the healthy places of the same split, so 5 % is what luck gives. Interval: bootstrap over patients.
2. Model B one scan early: share of the new tumours (all phases, earlier scan scored) that model B had marked there, at its
   own "new tumour" pass mark and at a low mark (0.5); days gained; luck = share that as many random places would reach.
3. Model B's marks on places without an outline: share that become an outlined new tumour at the next scan; random places.
Stops when a pair is missing. Usage: python -I summarise_014.py [--dir <EXP-014 folder>] [--card <results folder>]
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {"val": "validation", "test": "test"}


def boot(d, f, n=2000):
    """95 % interval of f(rows) over resampled patients."""
    g = [x.index.to_numpy() for _, x in d.reset_index(drop=True).groupby("patient")]
    d = d.reset_index(drop=True)
    rng, v = np.random.default_rng(0), []
    for _ in range(n):
        v.append(f(d.iloc[np.concatenate([g[i] for i in rng.integers(0, len(g), len(g))])]))
    v = np.array(v, float)
    v = v[np.isfinite(v)]
    return tuple(np.percentile(v, [2.5, 97.5])) if len(v) else (float("nan"),) * 2


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--dir", default=None)
    ap.add_argument("--card", default=os.path.join(HERE, "results"))
    ap.add_argument("--expect", type=int, default=0, help="number of pairs that must be there")
    a = ap.parse_args()
    E = os.path.join(a.project, "outputs", "experiments")
    d = a.dir or os.path.join(E, "EXP-014")
    def R(n):
        x = [pd.read_csv(f) for f in sorted(glob.glob(os.path.join(d, "measure", n + "_*.csv")))]
        return pd.concat([q for q in x if len(q)] or x[:1], ignore_index=True)     # empty files would turn numbers into text
    P, T, H, M = R("pairs"), R("tumours"), R("places"), R("marks")
    if P.pair_id.duplicated().any() or (a.expect and len(P) != a.expect):
        sys.exit("STOP: %d pairs measured, expected %d (or a pair twice)" % (len(P), a.expect))
    failed = P[P.status != "ok"]
    if len(failed) > 0.02 * len(P):
        sys.exit("STOP: %d of %d pairs failed" % (len(failed), len(P)))
    mark = json.load(open(os.path.join(E, "EXP-011b", "eval", "views", "strict", "outputs", "experiments", "EXP-011b-B", "pass_marks.json")))["lesion_threshold"]
    T["small"] = T.stratum.isin(["<10", "10-19"])
    pc = lambda x: "%.0f %%" % (100 * x)  # noqa: E731
    ci = lambda x: "%.0f to %.0f %%" % (100 * x[0], 100 * x[1])  # noqa: E731
    L = ["# EXP-014 part A: early tumours (look-back), %d pairs (%d failed)" % (len(P), len(failed)), "",
         "## 1. Were the new tumours (< 20 mm) already visible one scan earlier?", "",
         "| Patients | New tumours (patients) | Already dark at that place | 95 % interval | Luck (healthy places) | Median days between the scans |", "|---|---|---|---|---|---|"]
    keep = {}
    for sp in ("val", "test"):
        h = H[H.split == sp].dark_before.astype(float)
        lim = h.quantile(0.05)
        t = T[(T.split == sp) & T.small & T.dark_before.notna()].copy()
        t["dark"] = t.dark_before.astype(float) < lim
        keep[sp] = t
        rows = [(NAMES[sp], t), ("... < 10 mm", t[t.stratum == "<10"]), ("... 10-19 mm", t[t.stratum == "10-19"]),
                ("... liver cancer (HCC)", t[t.version == "v1"]), ("... other cancers", t[t.version == "v2"]),
                ("... scans at most 100 days apart", t[t.gap_days <= 100]), ("... more than 100 days", t[t.gap_days > 100])]
        for n, x in rows:
            if len(x) >= 10:
                L.append("| %s | %d (%d) | **%d (%s)** | %s | 5 %% | %.0f |" % (n, len(x), x.patient.nunique(), x.dark.sum(), pc(x.dark.mean()), ci(boot(x, lambda q: q.dark.mean())), x.gap_days.median()))
    L += ["", "## 2. Did model B mark them one scan early?", "",
          "| Patients | New tumours whose earlier scan model B had scored | Marked early at its pass mark | 95 % interval | Marked early at 0.5 | 95 % interval | Luck at 0.5 | Median days gained |", "|---|---|---|---|---|---|---|---|"]
    for sp in ("val", "test"):
        t = T[(T.split == sp) & T.t1_scored.astype(str).eq("True")].copy()
        t["s"] = t.early_score.astype(float)
        m = M[(M.split == sp)]
        k, r = m[(m.kind == "mark") & (m.score.astype(float) >= 0.5)], m[m.kind == "random"]
        by = r.groupby("pair_id").becomes_tumour.mean()
        luck = k.groupby("pair_id").size().mul(by, fill_value=0).sum() / max(1, len(t))
        for n, x in ((NAMES[sp], t), ("... < 20 mm", t[t.small]), ("... already dark there", t[t.pair_id.astype(str).add("_").add(t.tumour_id.astype(str)).isin(keep[sp][keep[sp].dark].pipe(lambda q: q.pair_id.astype(str) + "_" + q.tumour_id.astype(str)))])):
            if len(x) >= 10:
                e = x[x.s >= 0.5]
                L.append("| %s | %d (%d) | %d (%s) | %s | %d (%s) | %s | %s | %s |" % (n, len(x), x.patient.nunique(), (x.s >= mark).sum(), pc((x.s >= mark).mean()), ci(boot(x, lambda q: (q.s >= mark).mean())),
                                                                                       len(e), pc((x.s >= 0.5).mean()), ci(boot(x, lambda q: (q.s >= 0.5).mean())), pc(luck) if n == NAMES[sp] else "", "%.0f" % e.gap_days.median() if len(e) else "-"))
    L += ["", "## 3. Do model B's alarms on places without an outline become a tumour?", "",
          "| Patients | Marks | Number (patients) | A new tumour is outlined there at the next scan | 95 % interval | Luck (random places) |", "|---|---|---|---|---|---|"]
    for sp in ("val", "test"):
        m = M[M.split == sp]
        r = m[m.kind == "random"].groupby("pair_id").becomes_tumour.mean()
        s = pd.to_numeric(m.score, errors="coerce")
        for n, x in (("at or above the pass mark", m[(m.kind == "mark") & (s >= mark)]), ("0.5 up to the pass mark", m[(m.kind == "mark") & (s >= 0.5) & (s < mark)]), ("0.05 to 0.5", m[(m.kind == "mark") & (s < 0.5)])):
            if len(x) >= 10:
                L.append("| %s | %s | %d (%d) | %d (%s) | %s | %.1f %% |" % (NAMES[sp], n, len(x), x.patient.nunique(), x.becomes_tumour.sum(), pc(x.becomes_tumour.mean()), ci(boot(x, lambda q: q.becomes_tumour.mean())), 100 * x.pair_id.map(r).mean()))
    b = boot(keep["test"], lambda q: q.dark.mean()) if len(keep["test"]) else (0, 0)
    L += ["", "Rule 1 for part B (written before this measurement): test patients, share already dark, lower end of the interval above 10 %%: **%s** (%.0f %%)." % ("met" if b[0] > 0.10 else "not met", 100 * b[0]),
          "", "\"Dark\" is not proof of a tumour: rule 2 is the blinded picture check (`reading.py`)."]
    open(os.path.join(d, "summary.md"), "w").write("\n".join(L) + "\n")
    if a.card:
        os.makedirs(a.card, exist_ok=True)
        open(os.path.join(a.card, "EXP-014a_summary.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
