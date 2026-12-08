#!/usr/bin/env python3
"""EXP-006: lesion positions and sizes for small-lesion-focused patch sampling (nnUNetTrainer_SmallLesionSampling).

What: for every case of an nnU-Net preprocessed dataset (<nnUNet_preprocessed>/<dataset>/<data folder>/*_seg.b2nd), the
lesions = 3D components (26-connectivity) of labels 1 and 2 (malignant, haemangioma: the scored targets; ignore 3 and
background excluded); per lesion its in-plane maximum diameter on the 1 mm grid (lib/components.measure, voxel
centres, slices across array axis 0 = head-foot) and up to 500 voxel positions (seed 0) in nnU-Net's class_locations
format [channel 0, z, y, x]. Written to <dataset>/hope_lesion_locations/<case>.pkl as [(diameter_mm, int32 array)].
Reads only; nnU-Net's own files are not changed.

Usage: python -I lesion_locations.py --preprocessed <nnUNet_preprocessed>/<dataset> [--data-folder nnUNetPlans_3d_fullres]
"""
import argparse
import glob
import os
import pickle
import sys

import blosc2
import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data_pipeline", "lib"))
import components as C  # noqa: E402

MAX_POINTS = 500


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--preprocessed", required=True)
    ap.add_argument("--data-folder", default="nnUNetPlans_3d_fullres")
    args = ap.parse_args()
    src = os.path.join(args.preprocessed, args.data_folder)
    out = os.path.join(args.preprocessed, "hope_lesion_locations")
    os.makedirs(out, exist_ok=True)
    rng = np.random.default_rng(0)
    files = sorted(glob.glob(os.path.join(src, "*_seg.b2nd")))
    n_les = n_small = n_cases_without = 0
    for f in files:
        case = os.path.basename(f)[:-len("_seg.b2nd")]
        seg = np.asarray(blosc2.open(urlpath=f, mode="r")[:])[0]
        lab, k = ndimage.label(np.isin(seg, (1, 2)), structure=C.FULL)
        lesions = []
        for comp, box in enumerate(ndimage.find_objects(lab), 1):
            idx = np.argwhere(lab[box] == comp) + [s.start for s in box]
            d = C.measure(idx, (1.0, 1.0, 1.0), 0, centres=True)["inplane_max_diameter_mm"]
            pick = idx if len(idx) <= MAX_POINTS else idx[rng.choice(len(idx), MAX_POINTS, replace=False)]
            lesions.append((float(d), np.concatenate([np.zeros((len(pick), 1), int), pick], axis=1).astype(np.int32)))
        n_les += len(lesions)
        n_small += sum(d < 20 for d, _ in lesions)
        n_cases_without += not lesions
        part = os.path.join(out, case + ".pkl.part%d" % os.getpid())
        with open(part, "wb") as fh:
            pickle.dump(lesions, fh)
        os.replace(part, os.path.join(out, case + ".pkl"))
    print("cases %d (without lesions %d), lesions %d (< 20 mm %d) -> %s" % (len(files), n_cases_without, n_les, n_small, out))


if __name__ == "__main__":
    main()
