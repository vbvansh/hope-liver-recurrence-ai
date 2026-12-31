#!/usr/bin/env python3
"""The treated patients of EXP-016a and EXP-017a: liver cancer before + last scan clean; today a new tumour (yes) or still clean (no).

Old pairs: the "is the cancer back?" pairs of round 2 (both scans portal-venous). Extra pairs: every other contrast phase
(EXP-011/extra_recurrence_pairs.py). Rules for an extra pair, fixed on 31 Dec 2026 before any result:
  - the alignment is reliable (same flags as in round 2);
  - yes: at least one tumour labelled "new" by rule D4; no: no tumour outlined on today's scan;
  - no scan without contrast dye: a tumour is often invisible there, so "clean" cannot be trusted.
Splits are the patients' old splits; nobody changes sides.
Output <out> (default outputs/experiments/cohort/):
  group.csv     pair_id, patient, split, answer, new, source (old / extra), phases       extra.csv  the extra pairs only
  train_all.csv every training pair of round 2 plus the extra ones (way A), and the validation / test pairs of the cohort
  release/      the scorer's view of the validation and test pairs, laid out like round2/release (cases = links)
Local / elsewhere: old pairs from original_place.py; extra pairs from the memory map (smallest distance from the tumour to a place where
cancer was, edge to edge).
Usage: python -I cohort.py --project <HOPE_ROOT>        prints counts only
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
import SimpleITK as sitk
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))


def arr(f):
    return sitk.GetArrayFromImage(sitk.ReadImage(f))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", required=True)
    ap.add_argument("--labels-extra")
    ap.add_argument("--memory-extra")
    ap.add_argument("--out")
    ap.add_argument("--only-labelled", action="store_true", help="tests: use only the extra pairs that have labels")
    a = ap.parse_args()
    R2 = os.path.join(a.project, "outputs", "experiments", "round2")
    LX, MX = a.labels_extra or os.path.join(R2, "labels_extra"), a.memory_extra or os.path.join(R2, "memory_extra")
    out = a.out or os.path.join(a.project, "outputs", "experiments", "cohort")
    rel = os.path.join(out, "release")
    os.makedirs(os.path.join(rel, "lists"), exist_ok=True), os.makedirs(os.path.join(rel, "cases"), exist_ok=True)
    g = pd.read_csv(os.path.join(R2, "recurrence_group.csv"), dtype=str)
    pairs = pd.read_csv(os.path.join(R2, "pairs", "pairs.csv"), dtype=str, low_memory=False).set_index("pair_id", drop=False)
    x = pd.read_csv(os.path.join(R2, "pairs", "pairs_extra_label.csv"), dtype=str)
    lx = pd.read_csv(os.path.join(LX, "pairs.csv"), dtype={"pair_id": str}).set_index("pair_id")
    tx = pd.read_csv(os.path.join(LX, "tumours.csv"), dtype={"pair_id": str})
    x["answer"] = np.where(x.current_outlined == "True", "yes", "no")
    x["new"] = x.pair_id.map(lx.new)
    why = pd.Series("used", index=x.index)
    why[(x.answer == "yes") & (x.new == 0)] = "no clear new tumour"
    why[(x.prior_phase == "non-contrast") | (x.current_phase == "non-contrast")] = "a scan without dye"
    why[x.pair_id.map(lx.unreliable).fillna(False).astype(bool)] = "alignment not reliable"
    why[x.new.isna()] = "no alignment"
    print("extra pairs:", {"%s, %s" % k: v for k, v in x.groupby([x.answer, why]).size().to_dict().items()})
    x = x[why == "used"]
    old = g[g.answer.isin(["yes", "no"])]
    G = pd.concat([old[["pair_id", "patient", "split", "answer", "new"]].assign(source="old"), x[["pair_id", "patient", "split", "answer", "new"]].assign(source="extra")])
    G["new"] = G.new.astype(float).astype(int)
    G["phases"] = [pairs.prior_phase[p] + " > " + pairs.current_phase[p] for p in G.pair_id]
    split_of = g.drop_duplicates("patient").set_index("patient").split
    if (G.groupby("patient").split.nunique() > 1).any() or any(split_of.get(p, s) != s for p, s in zip(G.patient, G.split)) or G.pair_id.duplicated().any():
        sys.exit("STOP: a patient is in two splits, or a pair is listed twice")
    G.to_csv(os.path.join(out, "group.csv"), index=False, lineterminator="\n")
    G[G.source == "extra"].to_csv(os.path.join(out, "extra.csv"), index=False, lineterminator="\n")
    rest = g[(g.split == "train") & ~g.pair_id.isin(G.pair_id)][["pair_id", "patient", "split", "answer", "new"]].assign(source="round2")
    pd.concat([rest, G]).to_csv(os.path.join(out, "train_all.csv"), index=False, lineterminator="\n")
    # ---- links to the label maps of all pairs, release of the validation and test pairs
    for p, s in zip(G.pair_id, G.source):
        d = os.path.join(rel, "cases", p)
        if not os.path.lexists(d):
            os.symlink(os.path.relpath(os.path.join(R2, "labels", "maps", p) if s == "old" else os.path.join(LX, "maps", p), os.path.join(rel, "cases")), d)
    use = G[G.split != "train"]
    T = pd.concat([pd.read_csv(os.path.join(R2, "labels", "tumours.csv"), dtype={"pair_id": str}), tx])
    t = T[T.pair_id.isin(use.pair_id)]
    cls = t.label.map({"new": 1, "already there": 2, "unsure": 3})
    pd.DataFrame({"case_id": t.pair_id, "lesion_id": t.tumour_id, "class": cls, "inplane_max_diameter_mm": t.inplane_max_diameter_mm, "size_stratum": t.size_stratum,
                  "in_release": cls < 3}).to_csv(os.path.join(rel, "lesions.csv"), index=False, lineterminator="\n")
    label = {**pd.read_csv(os.path.join(R2, "labels", "pairs.csv"), dtype={"pair_id": str}).set_index("pair_id").pair_label.to_dict(), **lx.pair_label.to_dict()}
    version = use.pair_id.map(pairs.version).values
    pd.DataFrame({"case_id": use.pair_id.values, "dataset": ["CancerVerse_" + v for v in version], "diagnosis": np.where(use.new > 0, "NEW", "CN"), "pair_label": use.pair_id.map(label).values,
                  "type": np.where(use.new > 0, "appears", "clean"), "patient": use.patient.values, "split": use.split.values, "version": version, "recurrence": use.answer.eq("yes").values,
                  "answer": use.answer.values, "source": use.source.values}).to_csv(os.path.join(rel, "manifest.csv"), index=False, lineterminator="\n")
    place = [pd.read_csv(os.path.join(R2, "original_place_%s.csv" % s), dtype={"pair_id": str}) for s in ("val", "test")]
    place = pd.concat(place)
    place = place[(place.tumour > 0) & place.pair_id.isin(use.pair_id)].dropna(subset=["mm"])[["pair_id", "tumour", "mm"]]
    rows = []
    for p in use[(use.source == "extra") & (use.new > 0)].pair_id:
        gone = np.argwhere(arr(os.path.join(MX, p + ".nii.gz")) == 2)
        if len(gone):
            tree, ids = cKDTree(gone), arr(os.path.join(LX, "maps", p, "lesion_instances.nii.gz"))
            rows += [(p, int(i), float(tree.query(np.argwhere(ids == i))[0].min())) for i in tx[(tx.pair_id == p) & (tx.label == "new")].tumour_id if (ids == i).any()]
    pd.concat([place, pd.DataFrame(rows, columns=place.columns)]).rename(columns={"pair_id": "case_id", "tumour": "lesion_id"}).to_csv(os.path.join(rel, "places.csv"), index=False, lineterminator="\n")

    def write(name, ids):
        with open(os.path.join(rel, "lists", name + ".txt"), "w") as f:
            f.write("".join(i + "\n" for i in sorted(ids)))
    for s in ("val", "test"):
        k = use[use.split == s]
        write(s, k.pair_id), write("answer_" + s, k.pair_id), write("recurrence_" + s, k[k.answer == "yes"].pair_id)
        write("appears_" + s, k[k.answer == "yes"].pair_id), write("clean_" + s, k[k.answer == "no"].pair_id), write("both_" + s, []), write("gone_" + s, [])
        write("old_" + s, k[k.source == "old"].pair_id), write("extra_" + s, k[k.source == "extra"].pair_id)
    v = use[use.split == "val"]
    write("val_passmark", [i for _, q in v.groupby("patient") for i in q.sample(min(3, len(q)), random_state=0).pair_id])
    for (s, w), q in G.groupby(["split", "answer"]):
        print("%-5s back: %-3s pairs %3d (old %3d, extra %3d), patients %3d, new tumours %4d" % (s, w, len(q), (q.source == "old").sum(), (q.source == "extra").sum(), q.patient.nunique(), q.new.sum()))
    print("patients with a recurrence: %d (before %d)" % (G[G.answer == "yes"].patient.nunique(), old[old.answer == "yes"].patient.nunique()))


if __name__ == "__main__":
    main()
