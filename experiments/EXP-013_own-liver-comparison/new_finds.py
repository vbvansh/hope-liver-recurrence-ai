#!/usr/bin/env python3
"""EXP-013 pictures for paper A: the small tumours (< 20 mm) nnU-Net never marks, at 1 false alarm per scan of the joined method.

Folders: now_found/ (nnU-Net has no mark, the joined method finds it), still_missed/, new_false_alarms/ (the strongest alarms
that come from the new spots; at most 60). Drawing = evaluation/pictures.py (whole slice + 4x zoom; green truth, red the
joined method's marks, yellow ignore). index.csv holds case ids: keep on disk. Development data (cross-validation).
Usage: python -I new_finds.py --view <EXP-013/A_007b> --release <processed/v1> --out <folder> [--method joined_full]
       [--split dev]   (test check: --method joined_noown --split test; test pictures only to look, never to tune)
"""
import argparse
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "evaluation"))
import pictures as P  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--view", required=True)
    ap.add_argument("--release", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--method", default="joined_full")
    ap.add_argument("--split", default="dev")
    ap.add_argument("--rate", type=float, default=1.0)
    a = ap.parse_args()
    R = lambda m, f: list(csv.DictReader(open(os.path.join(a.view, "outputs", "experiments", m, "score_" + a.split, f))))  # noqa: E731
    num = lambda x: None if x in ("", "None") else float(x)  # noqa: E731
    n = sum(bool(l.strip()) for l in open(os.path.join(a.view, "outputs", "experiments", a.method, a.split + "_cases.txt")))
    cand = R(a.method, "candidates.csv")
    fp = sorted((float(r["score"]) for r in cand if r["status"] not in ("TP", "neutral")), reverse=True)
    thr = fp[int(a.rate * n)]
    old = {(r["case_id"], r["candidate"]) for r in R("nnunet", "candidates.csv")}
    never = {(r["case_id"], r["lesion_id"]) for r in R("nnunet", "lesions.csv") if num(r["matched_score"]) is None and r["stratum"] in ("<10", "10-19")}
    items = {}
    for r in R(a.method, "lesions.csv"):
        if (r["case_id"], r["lesion_id"]) in never:
            s = num(r["matched_score"])
            ok = s is not None and s > thr
            items.setdefault(r["case_id"], []).append(("now_found" if ok else "still_missed", "t", int(r["lesion_id"]), "%s | tumour %.1f mm | nnU-Net: no mark | joined score %s, needed %.3f" % (
                "NOW FOUND" if ok else "STILL MISSED", float(r["inplane_max_diameter_mm"]), "-" if s is None else "%.3f" % s, thr)))
    new = sorted((r for r in cand if r["status"] not in ("TP", "neutral") and float(r["score"]) > thr and (r["case_id"], r["candidate"]) not in old), key=lambda r: -float(r["score"]))
    for r in new[:60]:
        items.setdefault(r["case_id"], []).append(("new_false_alarms", "c", int(r["candidate"]), "FALSE ALARM from a new spot | joined score %.3f, needed %.3f" % (float(r["score"]), thr)))
    above = {}
    for r in cand:
        if float(r["score"]) > thr:
            above.setdefault(r["case_id"], []).append(int(r["candidate"]))
    count, index = {}, []
    for c in sorted(items):
        d = os.path.join(a.release, "cases", c)
        img, ins, lab = (P.read(os.path.join(d, f + ".nii.gz")) for f in ("image_pvp", "lesion_instances", "lesion_label"))
        m = P.read(os.path.join(a.view, "outputs", "experiments", a.method, "candidates_" + a.split, c + "_candidates.nii.gz"))
        ans = np.isin(m, above.get(c, [])) & (m > 0)
        for folder, kind, i, cap in items[c]:
            mask = (ins == i) if kind == "t" else (m == i)
            z, r, k = P.item_slice(mask)
            count[folder] = count.get(folder, 0) + 1
            os.makedirs(os.path.join(a.out, folder), exist_ok=True)
            name = "%s_%03d.png" % (folder, count[folder])
            P.picture(P.overlay(img[z], ((lab == 1) & (ins > 0))[z], ans[z], (lab == 3)[z]), r, k, cap).save(os.path.join(a.out, folder, name))
            index.append({"folder": folder, "file": name, "case_id": c, "item": i})
    with open(os.path.join(a.out, "index.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["folder", "file", "case_id", "item"], lineterminator="\n")
        w.writeheader(); w.writerows(index)
    print("pictures:", ", ".join("%s %d" % kv for kv in sorted(count.items())), "| new alarms in all %d of %d" % (len(new), int(a.rate * n)))


if __name__ == "__main__":
    main()
