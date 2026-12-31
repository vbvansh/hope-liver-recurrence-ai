#!/usr/bin/env python3
"""Predictions of an nnU-Net run (any trainer) for evaluate.sh WITHOUT probability files on disk (69 MB per scan pair, 52 GB per run).

Every pair is predicted with the trained network (nnU-Net's own predictor: same windows, mirroring and preprocessing as nnUNetv2_predict),
and the marks are made at once in memory with evaluation/candidates_from_nnunet.py (same levels, same rule), so the result equals the
way through .npz files. Finished pairs are skipped.
Output: --out/cand_<split>/{<pair>_candidates.nii.gz, scores.csv, patient_scores.csv}, and DONE.
Usage (envs/totalseg, one GPU, nnUNet_* and nnUNet_extTrainer set as for the training):
  python predict_direct.py --model <.../nnUNetTrainer__plans__3d_fullres> --raw <Dataset folder> --lists <round2/release/lists>
         --splits val test --out <outputs/experiments/<run>>
"""
import argparse
import csv
import glob
import os
import sys
import time

import numpy as np
import SimpleITK as sitk
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "evaluation"))
from candidates_from_nnunet import candidates, patient_score  # noqa: E402
LEVELS, MIN_VOXELS = [0.5, 0.2, 0.05, 0.01, 0.002], 15               # defaults of candidates_from_nnunet.py


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--model", required=True)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--lists", required=True)
    ap.add_argument("--splits", nargs="+", default=["val", "test"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    from nnunetv2.inference.predict_from_raw_data import nnUNetPredictor
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    p = nnUNetPredictor(tile_step_size=0.5, use_gaussian=True, use_mirroring=True, perform_everything_on_device=dev.type == "cuda", device=dev, verbose=False,
                        verbose_preprocessing=False, allow_tqdm=False)
    p.initialize_from_trained_model_folder(a.model, use_folds=(0,), checkpoint_name="checkpoint_final.pth")
    reader = p.plans_manager.image_reader_writer_class()
    for split in a.splits:
        out, src = os.path.join(a.out, "cand_" + split), os.path.join(a.raw, "imagesTs" if split == "test" else "imagesTr")
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(a.lists, split + ".txt")) as f:
            ids = [x.strip() for x in f if x.strip()]
        ids, t0 = ids[: a.limit] if a.limit else ids, time.time()
        for n, c in enumerate(ids, 1):
            row = os.path.join(out, "." + c + ".csv")                # one small file per pair, so that a stopped job can go on
            if os.path.exists(row):
                continue
            files = sorted(glob.glob(os.path.join(src, c + "_[0-9][0-9][0-9][0-9].nii.gz")))
            x, prop = reader.read_images(files)
            prob = p.predict_single_npy_array(x, prop, None, None, True)[1]
            m, rows = candidates(prob[1].astype(np.float32), LEVELS, MIN_VOXELS)
            ref = sitk.ReadImage(files[0])
            img = sitk.GetImageFromArray(m)
            img.CopyInformation(ref)
            sitk.WriteImage(img, os.path.join(out, c + "_candidates.nii.gz"), True)
            with open(row + ".part", "w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(["pair", "%.6f" % patient_score(prob[1].astype(np.float32), m)])
                w.writerows([(k, "%.6f" % s, lev, v) for k, s, lev, v in rows] or [(0, "0", "", 0)])   # as candidates_from_nnunet.py writes them
            os.replace(row + ".part", row)
            if n % 25 == 0:
                print("  %s %d / %d, %.1f min" % (split, n, len(ids), (time.time() - t0) / 60), flush=True)
        S, B = [], []
        for c in ids:
            with open(os.path.join(out, "." + c + ".csv"), newline="") as f:
                r = list(csv.reader(f))
            B.append((c, r[0][1]))
            S += [[c] + q for q in r[1:]]
        for name, head, data in (("scores.csv", ("case_id", "candidate_id", "score", "level", "voxels"), S), ("patient_scores.csv", ("case_id", "score"), B)):
            with open(os.path.join(out, name), "w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(head), w.writerows(data)
        print("%s done: %d pairs, %d marks" % (split, len(ids), len(S)), flush=True)
    open(os.path.join(a.out, "CAND_DONE"), "w").close()


if __name__ == "__main__":
    main()
