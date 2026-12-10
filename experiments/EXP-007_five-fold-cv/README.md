# EXP-007: 5-fold cross-validation of the best baseline

| Field | Value |
|---|---|
| ID | EXP-007 |
| Owner | data-lead |
| Status | running (started 9 Dec 2026) |
| Started / finished | 2026-12-07 / – |
| Parent experiment | EXP-001 (run EXP-007a) and EXP-005 (run EXP-007b) |
| Data | Release v1.1 (843 patients, split 588 / 85 / 170), 1 × 1 × 1 mm grid <!-- say if resampled --> |
| Phases used | EXP-007a: NC, AP, PVP, DP (Dataset501); EXP-007b: PVP only (Dataset502) |
| Split evaluated | cross-validation (673 train + val patients) + test with the 5-model ensemble |
| Code commit | <!-- git rev-parse --short HEAD --> |
| Job IDs | <!-- SGE job IDs or other cluster IDs --> |

## 1. Question and hypothesis

How reliable are our small-lesion numbers? With 5-fold cross-validation every train + validation patient gets a prediction from a model that never saw them (308 lesions < 20 mm instead of 30). It is also the standard nnU-Net set-up (5-model ensemble) that reviewers expect for a baseline. Decided 9 Dec 2026 (data lead): both candidate models, 4 phases (EXP-001 settings) and PVP only (EXP-005 settings): 10 trainings. Main question: is the difference between 4 phases and PVP only real when ~300 small lesions decide?

## 2. What changes compared with the parent

Number of folds: 1 → 5 (patient-wise, stratified like the official split; the test set unchanged). Folds 1–5 are added to `splits_final.json` of both datasets by `make_folds.py` (same folds for both; fold 0 = official split kept; backup `splits_final_official_only.json`; counts in `results/folds_summary.md`: 134–135 patients per fold, every tumour type in every fold, 1,108 lesions, 308 < 20 mm). Re-exporting a dataset with `nnunet_export.py` writes one fold again: then rerun `make_folds.py` (identical folds). Pass marks are chosen on the pooled cross-validation predictions (673 patients) instead of 85; the test is predicted once by the 5 fold models together.

## 3. Setup

| Item | Value |
|---|---|
| Model / architecture | nnU-Net v2.8.1 ResEnc M (`nnUNetResEncUNetMPlans`, `nnUNetTrainer`), as EXP-001 / EXP-005 |
| Input (phases, patch size, grid) | 4 phases (EXP-007a) or PVP (EXP-007b); patch 112 × 128 × 160; release 1 mm grid |
| Loss | nnU-Net default (Dice + cross-entropy; class 3 = ignore label) |
| Sampling / augmentation | nnU-Net default |
| Training (epochs × iterations, batch, optimiser, learning rate) | 1,000 × 250 per fold, batch 2, SGD Nesterov 0.99, poly from 0.01 |
| Folds | 1–5 of `splits_final.json` (fold k: validation = group k, ~135 patients; training = the other ~538) |
| Hardware and time | 10 trainings, each 1 GPU ≥ 24 GB (`experiments/nnunet_cv_run.sh`, array 1–5 per model), ~1 day per fold on an A6000; test prediction with all 5 folds ~2 h per model (`nnunet_cv_predict.sh`); evaluation CPU ~1–1.5 h per model (`nnunet_cv_evaluate.sh`); smoke test first (`nnunet_cv_smoke.sh`) |
| Storage | probabilities until scored: ~53 GB (cross-validation) + ~14 GB (test) per model; checkpoints ~1.6 GB per fold |

## 4. How to run

```bash
cd <project path>/hope-liver-recurrence-ai
qsub experiments/nnunet_cv_smoke.sh
qsub -hold_jid hope_cv_smoke -t 1-5 -N hope_cv_4ph experiments/nnunet_cv_run.sh EXP-007a nnUNetResEncUNetMPlans nnUNetTrainer 501
qsub -hold_jid hope_cv_smoke -t 1-5 -N hope_cv_pvp experiments/nnunet_cv_run.sh EXP-007b nnUNetResEncUNetMPlans nnUNetTrainer 502
qsub -hold_jid hope_cv_4ph -N hope_cvpred_4ph experiments/nnunet_cv_predict.sh EXP-007a nnUNetResEncUNetMPlans nnUNetTrainer 501
qsub -hold_jid hope_cv_pvp -N hope_cvpred_pvp experiments/nnunet_cv_predict.sh EXP-007b nnUNetResEncUNetMPlans nnUNetTrainer 502
qsub -hold_jid hope_cvpred_4ph -N hope_cveval_4ph experiments/nnunet_cv_evaluate.sh EXP-007a nnUNetResEncUNetMPlans nnUNetTrainer 501
qsub -hold_jid hope_cvpred_pvp -N hope_cveval_pvp experiments/nnunet_cv_evaluate.sh EXP-007b nnUNetResEncUNetMPlans nnUNetTrainer 502
```

Guards: the trainings stop at once without `work/nnunet_smoke/CV_SMOKE_DONE` or when the fold is missing from `splits_final.json`; the prediction needs every fold's TRAIN_DONE, the evaluation the PREDICT_DONE. A stopped training task continues from its last checkpoint when resubmitted (`qsub -t <k> …` with the same arguments). Afterwards: paired tests `qsub experiments/nnunet_compare.sh --cv EXP-007a EXP-007b` (cross-validation + test).

## 5. Evaluation

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 26 Nov 2026)** | **Lesion level: every lesion numbered in `lesion_instances.nii.gz`, i.e. malignant (class 1) and haemangioma (class 2), as released. Ignore regions (class 3) are neutral: a detection on them is neither a hit nor a false alarm. Patient level: malignant diagnosis vs others (haemangioma patients and controls are negatives).** <!-- If this experiment adds a "malignant only" line, label those numbers clearly. --> |
| Evaluation code and version | |
| Lesion matching rule (fixed team rule, 26 Nov 2026) | A candidate hits a lesion when their 3D masks have IoU ≥ 0.1, matched one-to-one (extra candidates on a found lesion are false positives) |
| FROC points | 1/8, 1/4, 1/2, 1, 2, 4, 8 false positives per case |
| Size strata | < 20 mm (< 10 mm merged, Plan v2 rule), 20–29 mm, >= 30 mm |
| Ignore regions | class 3 never counted as true or false positive |

## 6. Results

<!-- Copy the main numbers into ../tracker.csv. Full tables go into results/ (small CSV files only). -->

| Metric | Value |
|---|---|
| FROC mean, lesions < 20 mm | |
| Sensitivity < 20 mm at 0.5 / 1 / 2 FP per case | |
| FROC mean, all lesions | |
| AP, all lesions | |
| Patient AUROC | |

## 7. What we learned

<!-- One paragraph: keep / drop / change, and why. Negative results are results: write them down. -->

## 8. Next step

<!-- The experiment this one leads to. -->

## 9. Files

<!-- Relative names only, never private paths. Big files stay on the cluster:
predictions -> outputs/experiments/EXP-007/, checkpoints -> checkpoints/EXP-007/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
