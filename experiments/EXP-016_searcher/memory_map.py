#!/usr/bin/env python3
"""EXP-016 / EXP-017, step 1: the memory map. Where in this liver was cancer on ANY earlier scan of the patient?

For every aligned scan pair, on the grid of the later scan (uint8):
  1  a tumour is outlined here on the last scan (still visible there)
  2  a tumour was outlined here on an older scan and is gone on the last scan = the place where a local recurrence would start
  0  no tumour known here
Two marks, because a model that sees many pairs with old tumours would otherwise learn that a marked place is never new.
How: the pairs of a patient are taken in time order. The older places on the last scan's grid (the memory map of the pair that ends
there, marks 1 and 2) are carried onto the later scan with the stored alignment (original_place.Back: affine, B-spline, start
shift; nearest neighbour). A piece that touches a tumour still visible on the last scan belongs to that tumour and is dropped.
Only earlier scans are used, never the later scan's own outlines. The data lead's outline review is applied (ignored outlines are
no tumours). Histories with a link that was never aligned are marked in the table (complete = False), and histories with a link whose
alignment was flagged by align_pairs.py as well (doubtful = True).
Outputs (--out, default <HOPE_ROOT>/outputs/experiments/round2/memory/): <pair_id>.nii.gz, tables/part_<task>.csv (pair, complete,
doubtful, older scans used, voxels of marks 1 and 2). Finished maps are skipped. Logs: counts only.
--links writes the list of missing links of all used pairs (round2/pairs/pairs_links.csv) for align_pairs.py, nothing else.
Usage: python -I memory_map.py --project <HOPE_ROOT> --links
       python -I memory_map.py --project <HOPE_ROOT> --task K --tasks N [--only-patients-of <pair ids>] [--out <folder>]
"""
import argparse
import glob
import os
import sys

import numpy as np
import pandas as pd
import SimpleITK as sitk
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "EXP-011_longitudinal-new-tumours"))
import cv_tables  # noqa: E402
from original_place import Back  # noqa: E402
NEEDED = ("affine.txt", "bspline.txt", "shift.txt", "covered.nii.gz", "prior_label_on_current.nii.gz", "prior_instances_on_current.nii.gz")


def carry(mask, grid_from, grid_to, folder):
    """Mask on the last scan's grid -> the later scan's grid (nearest neighbour). A quick pass at 4 mm with the mask made 6 mm wider
    finds the box where it lands; only that box is computed at full resolution."""
    b = Back(folder)
    img = sitk.GetImageFromArray(mask.astype(np.uint8))
    img.CopyInformation(grid_from)
    img.SetOrigin(tuple(float(v) for v in np.array(img.GetOrigin()) - b.shift))
    both = sitk.CompositeTransform(3)
    both.AddTransform(b.bend)
    both.AddTransform(b.affine)                                   # the last one added is applied first
    size = grid_to.GetSize()
    rough = sitk.Resample(sitk.BinaryDilate(img, (6, 6, 6)), [n // 4 + 1 for n in size], both, sitk.sitkNearestNeighbor, grid_to.GetOrigin(),
                          [4.0 * v for v in grid_to.GetSpacing()], grid_to.GetDirection(), 0, sitk.sitkUInt8)
    hit = np.argwhere(sitk.GetArrayViewFromImage(rough) > 0)
    out = np.zeros(size[::-1], bool)
    if len(hit):
        lo = [max(int(v) * 4 - 4, 0) for v in hit.min(0)[::-1]]
        hi = [min(int(v) * 4 + 5, n) for v, n in zip(hit.max(0)[::-1], size)]
        box = sitk.RegionOfInterest(grid_to, [b - a for a, b in zip(lo, hi)], lo)
        out[lo[2]:hi[2], lo[1]:hi[1], lo[0]:hi[0]] = sitk.GetArrayFromImage(sitk.Resample(img, box, both, sitk.sitkNearestNeighbor, 0)) > 0
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", required=True)
    ap.add_argument("--links", action="store_true")
    ap.add_argument("--task", type=int, default=1)
    ap.add_argument("--tasks", type=int, default=1)
    ap.add_argument("--only-patients-of", nargs="+", help="pair ids (tests)")
    ap.add_argument("--out")
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args()
    sitk.ProcessObject.SetGlobalDefaultNumberOfThreads(a.threads)
    R2 = os.path.join(a.project, "outputs", "experiments", "round2")
    aligned = os.path.join(a.project, "outputs", "experiments", "EXP-011a", "aligned")
    out = a.out or os.path.join(R2, "memory")
    pairs = pd.read_csv(os.path.join(R2, "pairs", "pairs.csv"), low_memory=False, dtype={"pair_id": str, "patient": str})
    ends = pairs.set_index("current_scan").pair_id.to_dict()       # scan -> the pair that ends there
    by_id = pairs.set_index("pair_id", drop=False)

    def ready(p):
        try:
            return set(NEEDED) <= set(os.listdir(os.path.join(aligned, p)))
        except FileNotFoundError:
            return False

    if a.links:
        need, used = set(), pd.read_csv(os.path.join(R2, "recurrence_group.csv"), dtype=str).pair_id
        for p in used:
            q = ends.get(by_id.loc[p].prior_scan)
            while q is not None:
                if not ready(q):
                    need.add(q)
                q = ends.get(by_id.loc[q].prior_scan)
        L = pairs[pairs.pair_id.isin(need)]
        L.to_csv(os.path.join(R2, "pairs", "pairs_links.csv"), index=False, lineterminator="\n")
        print("used pairs %d, missing links %d, by set %s" % (len(used), len(L), L.set.value_counts().to_dict()))
        return
    os.makedirs(os.path.join(out, "tables"), exist_ok=True)
    qc = pd.concat([pd.read_csv(f, dtype={"pair_id": str}) for f in glob.glob(os.path.join(aligned, "qc", "*.csv"))], ignore_index=True)
    flagged = set(qc[(qc.status == "ok") & qc.flag.notna() & (qc.flag != "")].pair_id)
    ignored = {"v1": {}, "v2": cv_tables.ignored_outlines(a.project)[0]}
    if a.only_patients_of:
        patients = sorted(set(by_id.loc[a.only_patients_of].patient))
    else:
        patients = sorted(set(pairs.patient))[a.task - 1::a.tasks]
    rows = []
    for n, patient in enumerate(patients, 1):
        done = {}                                                   # pair -> (map, grid, older scans, complete, doubtful)
        for r in pairs[pairs.patient == patient].sort_values("current_day").itertuples():
            if not ready(r.pair_id):
                continue
            folder, file = os.path.join(aligned, r.pair_id), os.path.join(out, r.pair_id + ".nii.gz")
            grid = sitk.ReadImage(os.path.join(folder, "prior_instances_on_current.nii.gz"))
            ids = sitk.GetArrayFromImage(grid)
            label = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(folder, "prior_label_on_current.nii.gz")))
            seen = (ids > 0) & (label == 1) & ~np.isin(ids, sorted(ignored[r.version].get(r.prior_scan, ())))
            before = ends.get(r.prior_scan)
            older, complete, doubtful, m = 0, True, r.pair_id in flagged, seen.astype(np.uint8)
            if before is not None:
                if before in done:
                    last, last_grid, older, complete, earlier_doubt = done[before]
                    older, doubtful = older + 1, doubtful or earlier_doubt
                    if last.any():
                        old = carry(last > 0, last_grid, grid, folder)
                        piece, k = ndimage.label(old, np.ones((3, 3, 3)))
                        keep = np.ones(k + 1, bool)
                        keep[np.unique(piece[seen])] = False
                        keep[0] = False
                        m[keep[piece] & ~seen] = 2
                else:
                    complete = False
            done[r.pair_id] = (m, grid, older, complete, doubtful)
            if not os.path.exists(file):
                img = sitk.GetImageFromArray(m)
                img.CopyInformation(grid)
                part = file[:-7] + ".part%d.nii.gz" % os.getpid()
                sitk.WriteImage(img, part, True)
                os.replace(part, file)
            rows.append((r.pair_id, r.split, complete, doubtful, older, int((m == 1).sum()), int((m == 2).sum())))
        if n % 10 == 0:
            print("  %d / %d patients" % (n, len(patients)), flush=True)
    T = pd.DataFrame(rows, columns=["pair_id", "split", "complete", "doubtful", "older_scans", "voxels_visible", "voxels_gone"])
    T.to_csv(os.path.join(out, "tables", "part_%03d.csv" % a.task), index=False, lineterminator="\n")
    print("done: %d patients, %d maps, %d with places that are gone, %d with an incomplete history" % (
        len(patients), len(T), (T.voxels_gone > 0).sum(), (~T.complete).sum()))


if __name__ == "__main__":
    main()
