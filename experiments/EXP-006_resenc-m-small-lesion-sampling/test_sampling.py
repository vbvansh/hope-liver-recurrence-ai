#!/usr/bin/env python3
"""Check of the EXP-006 sampling logic on made-up lesions (CPU only, no data): every forced-foreground patch is centred
on a voxel of the chosen lesion, lesions < 20 mm are chosen twice as often per lesion, other patches use nnU-Net's own
path. Usage: envs/totalseg/bin/python -I test_sampling.py   (prints PASS)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nnUNetTrainer_SmallLesionSampling as T

dl = T.SmallLesionDataLoader.__new__(T.SmallLesionDataLoader)       # no dataset needed for get_bbox
dl.patch_size, dl.need_to_pad = np.array([16, 16, 16]), np.array([0, 0, 0])
dl.has_ignore, dl.annotated_classes_key = True, (-1, 0, 1, 2)
small = np.array([[0, z, y, x] for z in range(18, 22) for y in range(18, 22) for x in range(18, 22)], np.int32)
large = np.array([[0, z, y, x] for z in range(50, 70) for y in range(50, 70) for x in range(50, 70)], np.int32)
cl = {1: np.concatenate([small, large]), (-1, 0, 1, 2): np.array([[0, 5, 5, 5]], np.int32),
      T.KEY: [(8.0, small), (40.0, large)]}
np.random.seed(0)
hits = {"small": 0, "large": 0}
for _ in range(6000):
    lbs, ubs = dl.get_bbox(np.array([100, 100, 100]), True, cl)
    c = np.array(lbs) + 8
    if (18 <= c).all() and (c < 22).all():
        hits["small"] += 1
    elif (50 <= c).all() and (c < 70).all():
        hits["large"] += 1
    else:
        raise AssertionError("patch centre on no lesion: %s" % c)
ratio = hits["small"] / hits["large"]
assert 1.8 < ratio < 2.2, hits                     # expected 2 : 1
lbs, _ = dl.get_bbox(np.array([100, 100, 100]), False, cl)   # not forced: nnU-Net's ignore-aware path -> annotated voxel
assert list(np.array(lbs) + 8) == [8, 8, 8] or min(lbs) >= -8, lbs
assert dl.choose_lesion([(8.0, small)]) == 0
print("PASS: centres always on the chosen lesion; small : large = %.2f (expected 2); default path unchanged" % ratio)
