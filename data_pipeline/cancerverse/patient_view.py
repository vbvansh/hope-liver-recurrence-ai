#!/usr/bin/env python3
"""CancerVerse: a patient view of the standardised scans (links only; decision of the data lead, 14 Dec 2026, option A).

What: the sample unit stays one CT scan (cases/<scan>/: one image + its outlines, what every model, nnU-Net link and the
scorer use). For browsing a patient's history, <release>/by_patient/<patient>/ gets one link per usable scan, in date
order:  <NN>_day<DDDD>_<phase>_<outlined | not-outlined>  ->  ../../cases/<scan>   (relative links: no private path,
no extra space). Scans left out (no liver found) get no link. A README.md in by_patient/ explains the names.
Version 1 reads <release>/manifest.csv; version 2 (built batch by batch, before its manifest exists) reads the
standardisation tables qc/scans_b*_task_*.csv (status ok). Rerunning adds missing links, keeps correct ones and stops
on a link that points elsewhere. Not part of the Drive release (release/checksums.py lists its folders by name).

Usage: python -I patient_view.py --version v1|v2 [--project <HOPE_ROOT>] [--release <dir>]
"""
import argparse
import csv
import glob
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
README = """# by_patient: one folder per patient (links only)

Each patient folder holds one link per usable CT scan of that patient, in date order:
`<NN>_day<DDDD>_<phase>_<outlined | not-outlined>` -> `../../cases/<scan>/` (the real files).

- `NN`: the scan's number in the patient's timeline (01 = first); `day`: days since the patient's first dated scan
  (`dayNA` = no date); `phase`: contrast phase from the CancerVerse metadata.
- `not-outlined`: the scan has no tumour outline: unknown, never tumour-free.
- The sample unit of models and the scorer is still one scan (`cases/<scan>/`); the patient split is in `manifest.csv`
  and `patients.csv` (every scan of a patient is in the patient's split).
"""


def rows_v1(release):
    for r in csv.DictReader(open(os.path.join(release, "manifest.csv"))):
        if r["excluded"] != "True":
            yield r["case_id"], r["patient"], r["day"], r["phase"], r["outlined"] == "True"


def rows_v2(release):
    for f in sorted(glob.glob(os.path.join(release, "qc", "scans_b*_task_*.csv"))):
        for r in csv.DictReader(open(f)):
            if r["status"] == "ok":
                yield r["cv_id"], r["patient"], r["day"], r["phase"], r["outlined"] == "True"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--version", choices=["v1", "v2"], required=True)
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--release", default=None, help="default <project>/processed/cancerverse_<version>")
    a = ap.parse_args()
    release = a.release or os.path.join(a.project, "processed", "cancerverse_" + a.version)
    scans = defaultdict(dict)
    for scan, patient, day, phase, outlined in (rows_v1 if a.version == "v1" else rows_v2)(release):
        if not os.path.isdir(os.path.join(release, "cases", scan)):
            sys.exit("STOP: a listed scan has no case folder")
        scans[patient][scan] = (day, phase or "not-recorded", outlined)
    view = os.path.join(release, "by_patient")
    made = kept = 0
    for patient, ss in scans.items():
        order = sorted(ss, key=lambda s: (float(ss[s][0]) if ss[s][0] not in ("", "nan") else 1e9, ss[s][1], s))
        os.makedirs(os.path.join(view, patient), exist_ok=True)
        for k, s in enumerate(order, 1):
            day, phase, outlined = ss[s]
            dtxt = "day%04d" % int(float(day)) if day not in ("", "nan") else "dayNA"
            name = "%02d_%s_%s_%s" % (k, dtxt, phase.replace(" ", "-"), "outlined" if outlined else "not-outlined")
            link, target = os.path.join(view, patient, name), os.path.join("..", "..", "cases", s)
            if os.path.islink(link):
                if os.readlink(link) != target:
                    sys.exit("STOP: an existing link points elsewhere (rerun after a change of the scan list?)")
                kept += 1
                continue
            os.symlink(target, link, target_is_directory=True)
            made += 1
    with open(os.path.join(view, "README.md"), "w") as f:
        f.write(README)
    broken = [l for l in glob.glob(os.path.join(view, "*", "*")) if os.path.islink(l) and not os.path.exists(l)]
    print("patient view: %d patients, %d links (%d new, %d kept), broken links %d" % (
        len(scans), made + kept, made, kept, len(broken)))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
