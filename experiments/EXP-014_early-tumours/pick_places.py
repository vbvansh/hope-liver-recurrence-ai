#!/usr/bin/env python3
"""EXP-014 part B, steps 3 and 4: pick early places of TRAINING patients by shape, and make the second blinded reading.

list   from measure.py --train: every new tumour < 20 mm whose place on the earlier scan was darker than 95 % of the healthy
       places, and every healthy place, each with the patient group (1-5) of the judge that has never seen the patient
       (same groups as judge.py --data B --fold) -> <out>/places_f<k>.csv
pick   after judge_places.py has scored each file with its own group's judge (<out>/scored_f<k>.csv): early places with a
       score above --limit (from step 1, fixed) -> <out>/picked.csv. Fewer than --least places: stops, no pictures.
       Then the reading: --n picked places (at most 1 per patient) and, for each, the healthy place with the nearest score
       (at most 1 per patient), in random order without any hint -> <out>/reading/, <out>/reading_key/ (do NOT open)
Logs: counts only. Usage: python -I pick_places.py list | pick --limit 0.4087 [--out <folder>]
"""
import argparse
import glob
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reading as R  # noqa: E402
KEEP = ["pair_id", "patient", "tumour_id", "z", "y", "x", "dark_before", "group"]


def groups_of(E):
    """Patient -> group 1-5, exactly as judge.py --data B --fold does it."""
    m = [pd.read_csv(os.path.join(E, *q, "manifest.csv")) for q in (("EXP-011b", "pair_release"), ("EXP-012", "train_added"))]
    names = sorted(set(pd.concat(m).query("split == 'train'").patient.astype(str)))
    return dict(zip(names, np.random.default_rng(0).permutation(len(names)) % 5 + 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=["list", "pick"])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--measured", default=None, help="folder of measure.py --train")
    ap.add_argument("--out", default=None)
    ap.add_argument("--limit", type=float)
    ap.add_argument("--least", type=int, default=100)
    ap.add_argument("--n", type=int, default=20)
    a = ap.parse_args()
    E = os.path.join(a.project, "outputs", "experiments")
    out = a.out or os.path.join(E, "EXP-014", "partB")
    os.makedirs(out, exist_ok=True)
    if a.what == "list":
        src = a.measured or os.path.join(E, "EXP-014", "measure_train")
        rd = lambda n: pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(src, n + "_*.csv")))], ignore_index=True)  # noqa: E731
        P, T, H = rd("pairs"), rd("tumours"), rd("places")
        if a.least and (len(P) != 1177 or P.pair_id.duplicated().any()):
            sys.exit("STOP: %d of 1177 training pairs measured (measure.sh train)" % P.pair_id.nunique())
        for q in (T, H):
            q["dark_before"] = pd.to_numeric(q.dark_before, errors="coerce")
        small = T[T.stratum.isin(["<10", "10-19"]) & T.dark_before.notna()]
        limit = H.dark_before.quantile(0.05)
        e = small[small.dark_before < limit].assign(group="early")[KEEP]
        d = pd.concat([e, H.assign(group="control")[KEEP]], ignore_index=True)
        d["fold"] = d.patient.astype(str).map(groups_of(E))
        if d.fold.isna().any():
            sys.exit("STOP: a patient without a group")
        for k in range(1, 6):
            d[d.fold == k].to_csv(os.path.join(out, "places_f%d.csv" % k), index=False, lineterminator="\n")
        print("training pairs %d (%d failed); new tumours < 20 mm %d, already dark one scan earlier %d (%.0f %%, luck 5 %%); healthy places %d" % (
            len(P), (P.status != "ok").sum(), len(small), len(e), 100 * len(e) / len(small), len(H)))
        return
    if a.limit is None:
        sys.exit("STOP: --limit is missing")
    d = pd.concat([pd.read_csv(os.path.join(out, "scored_f%d.csv" % k), dtype={"tumour_id": str}) for k in range(1, 6)], ignore_index=True)
    d = d.rename(columns={"judge_B": "judge"})
    e, h = d[d.group == "early"], d[d.group == "control"]
    p = e[e.judge >= a.limit]
    print("early places %d, score at least %.3f: %d (%.0f %%) of %d patients | healthy places %d, at least %.3f: %d (%.1f %%)" % (
        len(e), a.limit, len(p), 100 * len(p) / len(e), p.patient.nunique(), len(h), a.limit, (h.judge >= a.limit).sum(), 100 * (h.judge >= a.limit).mean()))
    p.to_csv(os.path.join(out, "picked.csv"), index=False, lineterminator="\n")
    if len(p) < a.least:
        print("RULE OF STEP 3 NOT MET: fewer than %d places, no reading" % a.least)
        return
    if os.path.exists(os.path.join(out, "reading", "your_answers.csv")) and pd.read_csv(os.path.join(out, "reading", "your_answers.csv"), dtype=str).answer.notna().any():
        sys.exit("STOP: there are answers already; not overwritten")
    x = p.sample(frac=1, random_state=0).groupby("patient", sort=False).head(1).head(a.n)
    free, c = h.sample(frac=1, random_state=0), []
    for v in x.sort_values("judge", ascending=False).judge:
        i = (free.judge - v).abs().idxmin()
        c.append(free.loc[i])
        free = free[free.patient != free.patient[i]]
    c = pd.DataFrame(c).assign(tumour_id="")
    q = lambda s: "%.2f (%.2f to %.2f)" % tuple(s.judge.quantile([.5, .25, .75]))  # noqa: E731
    k = R.write_places(pd.concat([x, c])[KEEP + ["judge"]], out, os.path.join(E, "EXP-011a", "aligned"))
    print("READING READY: %d pictures; judge's score, median and quartiles: early %s, healthy %s" % (len(k), q(x), q(c)))


if __name__ == "__main__":
    main()
