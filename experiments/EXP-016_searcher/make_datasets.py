#!/usr/bin/env python3
"""EXP-016, step 2: the scoring dataset of round 2 and the nnU-Net inputs with and without the memory map.

Pairs: both scans portal-venous, reliable alignment, the four used types (tumours on both dates, tumour appears, tumour gone,
clean): ALL of them are used for training too, because the memory map matters most when the last scan is clean (EXP-011b trained on
pairs with tumours on both dates only). Both datasets hold exactly the same pairs, labels and split; the only difference is the map.
  release (--release, default round2/release/), read by evaluation/scorer.py:
    cases -> ../labels/maps; lesions.csv (class 1 new, 2 already there, 3 unsure); manifest.csv (diagnosis NEW = at least one new
    tumour); places.csv (returning tumours: mm to the original place, from original_place.py)
    lists/ train, val, test; val_passmark (at most 3 pairs per patient, seed 0); <split>_pairlevel (without pairs that hold unsure
    tumours only); recurrence_<split> (recurrence group, pairs with a new tumour); answer_<split> ("is it back?", yes and no pairs);
    both, appears, gone, clean _<split>; groups.csv (patient of every pair)
  nnU-Net (links; the two marks of the memory map are written as two 0 / 1 images, round2/memory_channels/):
    Dataset521_R2_BothScans         _0000 later scan, _0001 earlier scan aligned onto it
    Dataset522_R2_BothScansMemory   + _0002 tumour still visible on the last scan, _0003 tumour was here and is gone
    labelsTr: 1 new, 2 already there, 3 = ignore; splits_final.json fold 0 = the patient split
Rerunning rewrites the tables, skips finished images and adds missing links. Logs: counts only.
Usage: python -I make_datasets.py --project <HOPE_ROOT> [--workers 6]
       tests: --memory <folder> --release <dir> --channels <dir> --base <nnunet folder> --only-with-map
"""
import argparse
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import SimpleITK as sitk

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "EXP-011_longitudinal-new-tumours"))
from make_pair_datasets import LABELS, link  # noqa: E402
DATASETS = {"Dataset521_R2_BothScans": ["CT", "CT"], "Dataset522_R2_BothScansMemory": ["CT", "CT", "noNorm", "noNorm"]}
TYPES = {"main": "both", "prior_not_outlined": "appears", "gone": "gone", "clean": "clean"}


def channels(job):
    """One memory map -> two 0 / 1 images on the later scan's grid. Returns the voxels of both marks."""
    src, image, out = job
    files = [out + "_visible.nii.gz", out + "_gone.nii.gz"]
    m = sitk.ReadImage(src)
    a = sitk.GetArrayFromImage(m)
    r = sitk.ImageFileReader()
    r.SetFileName(image)
    r.ReadImageInformation()
    if m.GetSize() != r.GetSize() or not np.allclose(m.GetOrigin(), r.GetOrigin(), atol=1e-2):
        raise RuntimeError("memory map and later scan lie on different grids")
    for k, f in enumerate(files, 1):
        if not os.path.exists(f):
            img = sitk.GetImageFromArray((a == k).astype(np.uint8))
            img.CopyInformation(m)
            part = f[:-7] + ".part%d.nii.gz" % os.getpid()
            sitk.WriteImage(img, part, True)
            os.replace(part, f)
    return int((a == 1).sum()), int((a == 2).sum())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", required=True)
    ap.add_argument("--memory")
    ap.add_argument("--release")
    ap.add_argument("--channels")
    ap.add_argument("--base")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--only-with-map", action="store_true", help="tests: silently leave out pairs without a map")
    a = ap.parse_args()
    P = a.project
    R2, aligned = os.path.join(P, "outputs", "experiments", "round2"), os.path.join(P, "outputs", "experiments", "EXP-011a", "aligned")
    memory, rel = a.memory or os.path.join(R2, "memory"), a.release or os.path.join(R2, "release")
    chan, base = a.channels or os.path.join(R2, "memory_channels"), a.base or os.path.join(P, "processed", "nnunet")
    maps = os.path.join(R2, "labels", "maps")
    pairs = pd.read_csv(os.path.join(R2, "pairs", "pairs.csv"), low_memory=False, dtype={"pair_id": str, "patient": str})
    lab = pd.read_csv(os.path.join(R2, "labels", "pairs.csv"), dtype={"pair_id": str}).set_index("pair_id")
    T = pd.read_csv(os.path.join(R2, "labels", "tumours.csv"), dtype={"pair_id": str})
    group = pd.read_csv(os.path.join(R2, "recurrence_group.csv"), dtype=str).set_index("pair_id")
    use = pairs[pairs.pair_id.isin(group.index)].copy()            # recurrence_group.csv holds exactly the used pairs
    has = use.pair_id.map(lambda p: os.path.exists(os.path.join(memory, p + ".nii.gz")))
    if not has.all() and not a.only_with_map:
        sys.exit("STOP: %d of %d used pairs have no memory map (run memory.sh maps first)" % ((~has).sum(), len(use)))
    use = use[has]
    use["type"], use["pair_label"] = use.set.map(TYPES), use.pair_id.map(lab.pair_label)
    use["new"] = use.pair_id.map(lab.new).astype(int)
    if lab.unreliable[use.pair_id].astype(bool).any() or use.type.isna().any():
        sys.exit("STOP: the list of used pairs holds an unreliable or unknown pair")
    # ---- release
    os.makedirs(os.path.join(rel, "lists"), exist_ok=True)
    link(os.path.relpath(maps, rel), os.path.join(rel, "cases"))
    t = T[T.pair_id.isin(use.pair_id)]
    cls = t.label.map({"new": 1, "already there": 2, "unsure": 3})
    pd.DataFrame({"case_id": t.pair_id, "lesion_id": t.tumour_id, "class": cls, "inplane_max_diameter_mm": t.inplane_max_diameter_mm,
                  "size_stratum": t.size_stratum, "in_release": cls < 3}).to_csv(os.path.join(rel, "lesions.csv"), index=False, lineterminator="\n")
    g = group.loc[use.pair_id]
    pd.DataFrame({"case_id": use.pair_id.values, "dataset": ("CancerVerse_" + use.version).values, "diagnosis": np.where(use.new > 0, "NEW", "CN"),
                  "pair_label": use.pair_label.values, "type": use.type.values, "patient": use.patient.values, "split": use.split.values,
                  "version": use.version.values, "recurrence": g.recurrence.values, "answer": g.answer.fillna("").values}).to_csv(
        os.path.join(rel, "manifest.csv"), index=False, lineterminator="\n")
    place = pd.concat([pd.read_csv(f, dtype={"pair_id": str}) for f in sorted(glob.glob(os.path.join(R2, "original_place_*.csv")))])
    place = place[(place.tumour > 0) & place.pair_id.isin(use.pair_id)].dropna(subset=["mm"])
    place[["pair_id", "tumour", "mm"]].rename(columns={"pair_id": "case_id", "tumour": "lesion_id"}).to_csv(
        os.path.join(rel, "places.csv"), index=False, lineterminator="\n")

    def write(name, ids):
        open(os.path.join(rel, "lists", name + ".txt"), "w").write("".join(i + "\n" for i in sorted(ids)))

    recurrence = use.pair_id.map(group.recurrence) == "True"
    answer = use.pair_id.map(group.answer).isin(["yes", "no"])
    for sp in ("train", "val", "test"):
        k = use.split == sp
        write(sp, use[k].pair_id)
        write(sp + "_pairlevel", use[k & (use.pair_label != "unsure_only")].pair_id)
        write("recurrence_" + sp, use[k & recurrence & (use.new > 0)].pair_id)
        write("answer_" + sp, use[k & answer].pair_id)
        for ty in TYPES.values():
            write("%s_%s" % (ty, sp), use[k & (use.type == ty)].pair_id)
    v = use[use.split == "val"]
    write("val_passmark", [i for _, q in v.groupby("patient") for i in q.sample(min(3, len(q)), random_state=0).pair_id])
    use[["pair_id", "patient"]].rename(columns={"pair_id": "case_id", "patient": "group"}).to_csv(
        os.path.join(rel, "lists", "groups.csv"), index=False, lineterminator="\n")
    # ---- memory channels
    os.makedirs(chan, exist_ok=True)
    scan = {r.pair_id: os.path.join(P, "processed", "cancerverse_%s" % r.version, "cases", r.current_scan, "image.nii.gz") for r in use.itertuples()}
    with ProcessPoolExecutor(a.workers) as ex:
        size = list(ex.map(channels, [(os.path.join(memory, p + ".nii.gz"), scan[p], os.path.join(chan, p)) for p in use.pair_id], chunksize=8))
    # ---- nnU-Net
    made, trval = 0, use[use.split != "test"]
    for name, kinds in DATASETS.items():
        d = os.path.join(base, "nnUNet_raw", name)
        for sub in ("imagesTr", "labelsTr", "imagesTs"):
            os.makedirs(os.path.join(d, sub), exist_ok=True)
        for r in use.itertuples():
            src = [scan[r.pair_id], os.path.join(aligned, r.pair_id, "prior_on_current.nii.gz"),
                   os.path.join(chan, r.pair_id + "_visible.nii.gz"), os.path.join(chan, r.pair_id + "_gone.nii.gz")][:len(kinds)]
            for c, s in enumerate(src):
                if not os.path.exists(s):
                    sys.exit("STOP: an input image is missing (channel %d)" % c)
                made += link(s, os.path.join(d, "imagesTs" if r.split == "test" else "imagesTr", "%s_%04d.nii.gz" % (r.pair_id, c)))
            if r.split != "test":
                made += link(os.path.join(maps, r.pair_id, "lesion_label.nii.gz"), os.path.join(d, "labelsTr", r.pair_id + ".nii.gz"))
        json.dump({"channel_names": {str(c): k for c, k in enumerate(kinds)}, "labels": LABELS, "numTraining": len(trval), "file_ending": ".nii.gz",
                   "name": name, "description": "EXP-016: later scan + aligned earlier scan" + (" + memory map" if len(kinds) == 4 else "")},
                  open(os.path.join(d, "dataset.json"), "w"), indent=1)
        os.makedirs(os.path.join(base, "nnUNet_preprocessed", name), exist_ok=True)
        json.dump([{"train": sorted(trval[trval.split == "train"].pair_id), "val": sorted(trval[trval.split == "val"].pair_id)}],
                  open(os.path.join(base, "nnUNet_preprocessed", name, "splits_final.json"), "w"), indent=1)
    if (use.groupby("patient").split.nunique() > 1).any():
        sys.exit("STOP: a patient is in two splits")
    c = use.split.value_counts()
    print("used pairs %d (train %d / val %d / test %d); new tumours %d, already there %d, unsure %d; links made %d" % (
        len(use), c.get("train", 0), c.get("val", 0), c.get("test", 0), (cls == 1).sum(), (cls == 2).sum(), (cls == 3).sum(), made))
    print("memory map: pairs with a tumour still visible %d, pairs with a place that is gone %d" % (sum(x > 0 for x, _ in size), sum(y > 0 for _, y in size)))
    print("lists: " + ", ".join("%s %d" % (os.path.basename(f)[:-4], sum(1 for _ in open(f))) for f in sorted(glob.glob(os.path.join(rel, "lists", "*.txt")))))


if __name__ == "__main__":
    main()
