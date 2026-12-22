#!/usr/bin/env python3
"""Counted tumours of the standardised CancerVerse scans, for EXP-011 (one table for v1 and v2).

v1: the final processed/cancerverse_v1/lesions.csv (class 1 after the outline review, in_release = counted).
v2 (built batch by batch, its final tables come only after batch 5): the standardisation tables
processed/cancerverse_v2/qc/lesions_b<B>_task_*.csv (class-1 tumours; a scan re-processed after a failure has its rows
once more: the last ones are kept) minus the outlines the data lead set to ignore in that batch's review
(outputs/cancerverse/v2_general/outline_check/batch_<B>/decisions.csv); a tumour counts when it is on the 1 mm grid and
not ignored. Batches without a review yet are marked provisional.

lesions(project, version) -> DataFrame: case_id, lesion_id, inplane_max_diameter_mm, size_stratum, in_release, batch,
provisional.
ignored_outlines(project) -> ({cv_id: {lesion_id, ...}}, {reviewed batch, ...}): the v2 outlines set to ignore in the
reviews (used by label_tumours.py to correct tumour maps that were aligned before their batch's review was applied).
"""
import glob
import os
import re

import pandas as pd

COLS = ["case_id", "lesion_id", "inplane_max_diameter_mm", "size_stratum", "in_release", "batch", "provisional"]


def lesions(project, version):
    if version == "v1":
        l = pd.read_csv(os.path.join(project, "processed", "cancerverse_v1", "lesions.csv"), dtype={"case_id": str})
        l = l[l["class"] == 1].copy()
        l["in_release"] = l.in_release.astype(str) == "True"
        l["batch"], l["provisional"] = "", False
        return l[COLS].reset_index(drop=True)
    rows = []
    for f in sorted(glob.glob(os.path.join(project, "processed", "cancerverse_v2", "qc", "lesions_b*_task_*.csv"))):
        t = pd.read_csv(f, dtype={"cv_id": str})
        t["batch"] = re.search(r"lesions_b(\d+)_task", os.path.basename(f)).group(1)
        rows.append(t[t["class"] == 1])
    if not rows:
        return pd.DataFrame(columns=COLS)
    t = pd.concat(rows, ignore_index=True).drop_duplicates(["cv_id", "lesion_id"], keep="last")
    ignored, reviewed = ignored_outlines(project)
    on_grid = t.on_grid.astype(str) == "True"
    not_ign = [int(i) not in ignored.get(c, ()) for c, i in zip(t.cv_id, t.lesion_id)]
    out = pd.DataFrame({"case_id": t.cv_id, "lesion_id": t.lesion_id.astype(int), "inplane_max_diameter_mm": t.inplane_max_diameter_mm,
                        "size_stratum": t.size_stratum, "in_release": on_grid & pd.Series(not_ign, index=t.index),
                        "batch": t.batch, "provisional": ~t.batch.isin(reviewed)})
    return out[COLS].reset_index(drop=True)


def ignored_outlines(project):
    ignored, reviewed = {}, set()
    for f in glob.glob(os.path.join(project, "outputs", "cancerverse", "v2_general", "outline_check", "batch_*", "decisions.csv")):
        reviewed.add(re.search(r"batch_(\d+)", f).group(1))
        d = pd.read_csv(f, dtype={"cv_id": str})
        for c, i in zip(d.loc[d.decision == "ignore", "cv_id"], d.loc[d.decision == "ignore", "lesion_id"].astype(int)):
            ignored.setdefault(c, set()).add(int(i))
    return ignored, reviewed
