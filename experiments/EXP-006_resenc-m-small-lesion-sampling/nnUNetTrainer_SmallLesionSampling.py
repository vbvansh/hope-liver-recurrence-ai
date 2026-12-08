"""EXP-006 (HOPE): nnU-Net trainer with small-lesion-focused patch sampling. One change vs nnUNetTrainer.

What changes: where a "foreground" training patch is centred. nnU-Net's default (oversample_foreground_percent 0.33,
i.e. 1 of every 2 patches in a batch of 2) picks a foreground class and then a random voxel of that class, so big
lesions, which have far more voxels, get almost all of these patches. Here a foreground patch is centred on a random
voxel of one LESION: each lesion of the case is equally likely, lesions < 20 mm (in-plane maximum diameter on the
1 mm grid) count double (the team detector's choice). The box placement itself is nnU-Net's own (get_bbox). Patches
that are not forced to contain foreground, the loss, the network, augmentation and the schedule are unchanged.
The validation loader samples the same way, which affects only nnU-Net's pseudo-Dice monitoring; the final
validation and test predictions are whole-case and unaffected.

Lesion positions and sizes come from <nnUNet_preprocessed>/<dataset>/hope_lesion_locations/<case>.pkl, written once by
experiments/EXP-006_resenc-m-small-lesion-sampling/lesion_locations.py from the preprocessed labels (classes 1 and 2,
3D components with 26-connectivity). A case without such a file falls back to nnU-Net's default sampling.

Install: nnU-Net finds trainers only inside its own package, so this file is linked (not copied) into
envs/totalseg/.../nnunetv2/training/nnUNetTrainer/variants/sampling/ (command in the EXP-006 card).
Trainers: nnUNetTrainer_SmallLesionSampling (1,000 epochs) and nnUNetTrainer_SmallLesionSampling_1epoch (smoke test).
"""
import os
import pickle

import numpy as np
import torch

import nnunetv2.training.nnUNetTrainer.nnUNetTrainer as _base
from nnunetv2.training.dataloading.data_loader import nnUNetDataLoader
from nnunetv2.training.nnUNetTrainer.nnUNetTrainer import nnUNetTrainer

SMALL_MM, SMALL_WEIGHT = 20.0, 2.0
LESION_DIR = "hope_lesion_locations"
KEY = "__hope_lesions__"


class _WithLesions:
    """Dataset wrapper: adds the case's lesion list to properties['class_locations'][KEY]."""

    def __init__(self, dataset, folder):
        self._ds, self._folder, self._cache = dataset, folder, {}

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return getattr(self._ds, name)

    def __getitem__(self, identifier):
        return self.load_case(identifier)

    def load_case(self, identifier):
        data, seg, seg_prev, props = self._ds.load_case(identifier)
        if identifier not in self._cache:
            p = os.path.join(self._folder, identifier + ".pkl")
            if os.path.exists(p):
                with open(p, "rb") as f:
                    self._cache[identifier] = pickle.load(f)
            else:
                self._cache[identifier] = None
        props = dict(props)
        cl = dict(props["class_locations"])
        cl[KEY] = self._cache[identifier]
        props["class_locations"] = cl
        return data, seg, seg_prev, props


class SmallLesionDataLoader(nnUNetDataLoader):
    lesion_folder = None

    def __init__(self, data, *args, **kwargs):
        if self.lesion_folder:
            data = _WithLesions(data, self.lesion_folder)
        super().__init__(data, *args, **kwargs)

    def choose_lesion(self, lesions):
        """Index of the lesion to centre on: uniform over lesions, small ones weighted SMALL_WEIGHT."""
        w = np.array([SMALL_WEIGHT if d < SMALL_MM else 1.0 for d, _ in lesions], float)
        return int(np.random.choice(len(lesions), p=w / w.sum()))

    def get_bbox(self, data_shape, force_fg, class_locations, overwrite_class=None, verbose=False):
        lesions = class_locations.get(KEY) if class_locations else None
        cl = {k: v for k, v in class_locations.items() if k != KEY} if class_locations else class_locations
        if force_fg and lesions:
            _, coords = lesions[self.choose_lesion(lesions)]
            return super().get_bbox(data_shape, True, {1: coords}, overwrite_class=1, verbose=verbose)
        return super().get_bbox(data_shape, force_fg, cl, overwrite_class, verbose)


class nnUNetTrainer_SmallLesionSampling(nnUNetTrainer):
    def get_dataloaders(self):
        folder = os.path.join(self.preprocessed_dataset_folder_base, LESION_DIR)
        if not os.path.isdir(folder):
            raise RuntimeError("lesion locations missing: run lesion_locations.py for this dataset first (%s)" % folder)
        SmallLesionDataLoader.lesion_folder = folder
        original = _base.nnUNetDataLoader
        _base.nnUNetDataLoader = SmallLesionDataLoader  # used by nnUNetTrainer.get_dataloaders for both loaders
        try:
            return super().get_dataloaders()
        finally:
            _base.nnUNetDataLoader = original


class nnUNetTrainer_SmallLesionSampling_1epoch(nnUNetTrainer_SmallLesionSampling):
    def __init__(self, plans: dict, configuration: str, fold: int, dataset_json: dict,
                 device: torch.device = torch.device('cuda')):
        """smoke test only"""
        super().__init__(plans, configuration, fold, dataset_json, device)
        self.num_epochs = 1
