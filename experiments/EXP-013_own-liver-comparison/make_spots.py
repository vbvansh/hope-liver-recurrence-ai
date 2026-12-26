#!/usr/bin/env python3
"""EXP-013 step 1: run the finder (spots.py) on every scan and store what the judge needs, one small file per case.

What, per case: the scan cut to the liver area + 36 mm (HU -200..200 stored as 0..255), on follow-up pairs also the
aligned earlier scan (same grid); the finder's spots; the healthy reference places of the same liver; and, for training
and for the finder's own report only, the answer: which tumour each spot lies on (spots.answers) and one centre per tumour. The finder and the reference places
never see the tumour masks.
Data (--data):
  A  release v1.1, portal-venous scan, the 673 training + validation patients (judged by cross-validation, the same five
     patient groups as EXP-007b); classes 1 malignant, 2 haemangioma, 3 ignore
  B  follow-up pairs: EXP-011b's training + validation pairs and EXP-012's added pairs with a clean scan; classes 1 new,
     2 already there, 3 unsure / ignore
The test sets are not touched here.
Output (--out, default <HOPE_ROOT>/work/exp013/): <data>/<case>.npz, <data>/report_<task>.csv (no ids in the log).
~8 s per scan, 1.5 GB; finished cases are skipped. Usage: python -I make_spots.py --data A --task K --tasks N
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
import SimpleITK as sitk
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spots as S  # noqa: E402
MARGIN = 36


def read(p):
    return sitk.GetArrayFromImage(sitk.ReadImage(p))


def byte(a):
    return np.round((np.clip(a, -200, 200) + 200) * 255 / 400).astype(np.uint8)


def ids(p):
    return [l.strip() for l in open(p) if l.strip()]


def case_list(data, P, added=True):
    """[(case, image, liver, earlier or None, folder with the answer maps, split, group)]"""
    E = os.path.join(P, "outputs", "experiments")
    out = []
    if data == "A":
        rel = os.path.join(P, "processed", "v1", "cases")
        for c in ids(os.path.join(E, "EXP-007b", "cv_cases.txt")):
            d = os.path.join(rel, c)
            out.append((c, os.path.join(d, "image_pvp.nii.gz"), os.path.join(d, "liver_pvp.nii.gz"), None, d, "dev", c))
        return out
    raw = os.path.join(P, "processed", "nnunet", "nnUNet_raw", "Dataset512_EXP011B_WithPrior", "imagesTr")
    main = os.path.join(E, "EXP-011b", "pair_release")
    sets = [(main, raw)]
    for s in ("train", "val") if added else ():
        sets.append((os.path.join(E, "EXP-012", s + "_added"), os.path.join(P, "processed", "nnunet", "exp012_added", s, "B")))
    for rel, img in sets:
        m = pd.read_csv(os.path.join(rel, "manifest.csv"))
        for r in m[m.split != "test"].itertuples():
            im = os.path.join(img, r.case_id + "_0000.nii.gz")
            liver = os.path.join(os.path.dirname(os.path.realpath(im)), "liver.nii.gz")
            out.append((r.case_id, im, liver, os.path.join(img, r.case_id + "_0001.nii.gz"), os.path.join(rel, "cases", r.case_id),
                        r.split, r.patient))
    return out


def build(c):
    case, image, liver_p, earlier, ans, split, group = c
    img, liver = read(image).astype(np.float32), read(liver_p) > 0
    spots, ref, info = S.find(img, liver)
    lab, ins = read(os.path.join(ans, "lesion_label.nii.gz")), read(os.path.join(ans, "lesion_instances.nii.gz"))
    box = nd.find_objects((liver if liver.any() else np.ones_like(liver)).astype(np.uint8))[0]
    box = tuple(slice(max(0, s.start - MARGIN), min(n, s.stop + MARGIN)) for s, n in zip(box, img.shape))
    off = np.array([s.start for s in box])
    lab, ins = lab[box], ins[box]
    spots[:, :3] -= off
    tum = []
    for i, b in enumerate(nd.find_objects(ins), 1):
        if b is None:
            continue
        m = ins[b] == i
        p = np.argwhere(m)
        q = p[((p - p.mean(0)) ** 2).sum(1).argmin()] + [s.start for s in b]
        tum.append([*q, i, np.bincount(lab[b][m]).argmax(), len(p)])
    data = {"scan": byte(img[box]), "offset": off, "full_shape": np.array(img.shape), "spots": spots, "ref": ref - off,
            "spot_answer": S.answers(spots, ins, lab),
            "tumours": np.array(tum, np.int32).reshape(-1, 6), "median": info["median"], "noise": info["noise"],
            "area_ml": info["area_ml"], "split": split, "group": str(group)}
    if earlier:
        data["earlier"] = byte(read(earlier)[box].astype(np.float32))
    on = sum(int(ins[tuple(r)] > 0) for r in ref - off)
    reached = {int(i): k for k, i in reversed(list(enumerate(data["spot_answer"][:, 1]))) if i}
    rep = [{"class": t[4], "voxels": t[5], "rank": reached.get(int(t[3]), "")} for t in tum]
    return data, rep, len(ref), on


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--data", required=True, choices=["A", "B"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--task", type=int, default=1)
    ap.add_argument("--tasks", type=int, default=1)
    ap.add_argument("--without-added", action="store_true", help="B: only EXP-011b's pairs (tests before EXP-012's pairs exist)")
    ap.add_argument("--limit", type=int, default=0, help="only N cases, spread over the list (tests)")
    a = ap.parse_args()
    out = os.path.join(a.out or os.path.join(a.project, "work", "exp013"), a.data)
    os.makedirs(out, exist_ok=True)
    cases = case_list(a.data, a.project, not a.without_added)
    if len({c[0] for c in cases}) != len(cases):
        sys.exit("STOP: a case is listed twice")
    if a.limit:
        cases = cases[:: max(1, len(cases) // a.limit)][: a.limit]
    if not a.limit and a.task == 1:
        # the full list, so that training can stop when a case is missing. Written by task 1 only: on 25 Dec 2026 all
        # tasks wrote it in the same second and 11 of 60 crashed (renames of one file from several nodes race on NFS)
        with open(os.path.join(out, "expected.txt"), "w") as fh:
            fh.write("".join(c[0] + "\n" for c in cases))
    todo = cases[a.task - 1:: a.tasks]
    n_ref = n_on = done = skipped = 0
    rows = []
    for k, c in enumerate(todo, 1):
        dst = os.path.join(out, c[0] + ".npz")
        if os.path.exists(dst):
            skipped += 1
            continue
        data, rep, m, on = build(c)
        part = dst[:-4] + ".part%d.npz" % os.getpid()
        np.savez(part, **data)
        os.replace(part, dst)
        rows += [{"case": c[0], "split": c[5], **r} for r in rep]
        n_ref, n_on, done = n_ref + m, n_on + on, done + 1
        if k % 20 == 0:
            print("  %d / %d" % (k, len(todo)), flush=True)
    if rows:
        pd.DataFrame(rows).to_csv(os.path.join(out, "report_%d_%d.csv" % (a.task, os.getpid())), index=False, lineterminator="\n")
    print("data %s: %d cases made, %d already there; reference places %d, of them on an outlined tumour %d (%.1f %%)" % (
        a.data, done, skipped, n_ref, n_on, 100 * n_on / max(1, n_ref)))


if __name__ == "__main__":
    main()
