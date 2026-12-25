#!/usr/bin/env python3
"""Join finished candidate folders of one model (made by evaluation/candidates_from_nnunet.py) into one folder, so the
shared scorer can score them as one list (EXP-012: validation pairs + clean validation pairs for the second pass mark).

What: links to every <case>_candidates.nii.gz, and the rows of scores.csv / patient_scores.csv one after another.
Stops when a case is in two folders. Rerunning gives the same folder. Usage:
  python -I merge_candidates.py --sets <folder> <folder> ... --out <folder>
"""
import argparse
import csv
import glob
import os
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    seen = set()
    for d in a.sets:
        cases = {r["case_id"] for r in csv.DictReader(open(os.path.join(d, "patient_scores.csv")))}
        if seen & cases:
            sys.exit("STOP: a case is in two candidate folders")
        seen |= cases
        for f in glob.glob(os.path.join(d, "*_candidates.nii.gz")):
            dst = os.path.join(a.out, os.path.basename(f))
            if not os.path.islink(dst):
                os.symlink(os.path.abspath(f), dst)
    for name in ("scores.csv", "patient_scores.csv"):
        rows = [r for d in a.sets for r in csv.DictReader(open(os.path.join(d, name)))]
        with open(os.path.join(a.out, name), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print("candidates joined: %d cases" % len(seen))


if __name__ == "__main__":
    main()
