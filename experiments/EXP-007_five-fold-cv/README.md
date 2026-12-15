# EXP-007: 5-fold cross-validation of the best baseline

| Field | Value |
|---|---|
| ID | EXP-007 |
| Owner | data-lead |
| Status | done (11 Dec 2026) |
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

### Re-scored with scorer 1.3 (14 Dec 2026: lesion targets = cancers only, haemangiomas neutral; patient level unchanged)

Pass marks chosen again on validation / cross-validation by the same rules; the scorer 1.2 tables are kept in `results/scorer1.2/`. The text further down describes the scorer 1.2 results.

| Run, set | FROC < 20 mm (1.2 → 1.3) | FROC all | AP | Patient AUROC | Found / targets (1.2 → 1.3) |
|---|---|---|---|---|---|
| EXP-007a cross-validation | 0.694 → 0.717 | 0.858 → 0.865 | 0.840 → 0.841 | 0.966 → 0.966 | 927 / 1108 → 785 / 946 |
| EXP-007a test | 0.782 → 0.760 | 0.878 → 0.869 | 0.866 → 0.853 | 0.973 → 0.973 | 240 / 296 → 204 / 257 |
| EXP-007b cross-validation | 0.685 → 0.693 | 0.851 → 0.854 | 0.828 → 0.816 | 0.956 → 0.956 | 941 / 1108 → 761 / 946 |
| EXP-007b test | 0.814 → 0.798 | 0.878 → 0.869 | 0.867 → 0.852 | 0.953 → 0.953 | 252 / 296 → 197 / 257 |

Conclusions that changed:
- cross-validation, at the pass marks (McNemar) EXP-007a vs EXP-007b: small lesions found only by one 20 vs 30 (p 0.20) -> 28 vs 12 (p 0.017), all 33 vs 47 (p 0.15) -> 51 vs 27 (p 0.009): now significantly in favour of 4 phases; cv AP -0.025 for PVP only (p 0.007) now significant
- test: the earlier pass-mark advantage of EXP-007b (13 vs 4 small, p 0.049; all 21 vs 9, p 0.043) is gone (4 vs 7, p 0.55; 6 vs 13, p 0.17); FROC differences stay not significant


Scorer 1.2. Pass marks chosen on the pooled cross-validation predictions (673 patients), test scored once with them by the 5 fold models together. Tables: `results/EXP-007a_{cv,test}_*`, `results/EXP-007a_pass_marks.json`.

**EXP-007a (4 phases, done 10 Dec):** pass marks lesion 0.9834 (EXP-001: 0.9875), patient 0.9991 (EXP-001: 0.9986).

| | Cross-validation (673 patients, 1,108 lesions, 308 < 20 mm) | Test, 5 models together (170) | EXP-001 test (1 model) |
|---|---|---|---|
| FROC mean < 20 mm | **0.694** | 0.782 | 0.764 |
| Sensitivity < 20 mm at 0.5 / 1 / 2 FP | 0.724 / 0.750 / 0.753 | 0.805 / 0.816 / 0.816 | 0.770 / 0.782 / 0.805 |
| FROC mean all / AP | 0.858 / 0.840 | 0.878 / 0.866 | 0.859 / 0.852 |
| Patient AUROC | 0.966 | 0.973 | 0.968 |
| Patient sensitivity / specificity | 0.951 / 0.895 | 0.933 / 0.944 | 0.933 / 0.917 |
| At the pass mark: recall / precision / F1 | 0.837 / 0.848 / 0.842 | 0.811 / 0.916 / 0.860 (240 found, 22 false alarms) | 0.814 / 0.913 / 0.861 (241, 23) |

Paired test, test set, EXP-007a (5 models) vs EXP-001 (1 model): FROC < 20 mm +0.018 (95 % CI −0.040 to +0.079, p 0.57), all lesions +0.019 (p 0.27), AP +0.014 (p 0.44), AUROC +0.004 (p 0.47); at the pass marks < 20 mm 3 vs 6 (p 0.51), all 8 vs 9 (p 1.0). Table: `../comparisons/EXP-001_EXP-007a_test/summary.md`.

**EXP-007b (PVP only, done 11 Dec):** pass marks lesion 0.9686, patient 0.9951. Cross-validation: FROC < 20 mm 0.686, sensitivity < 20 mm at 0.5 / 1 / 2 FP 0.711 / 0.740 / 0.766, all 0.851, AP 0.828, AUROC 0.956, patient 0.951 / 0.902, recall / precision / F1 0.849 / 0.818 / 0.833 (941 / 1,108 found, 210 false alarms; EXP-007a 927, 166). Test (5 models): FROC < 20 mm **0.814**, at 0.5 / 1 / 2 FP 0.805 / 0.839 / 0.862, all 0.878, AP 0.867, AUROC 0.953, patient 0.940 / 0.944, 252 / 296 found, 25 false alarms.

**Paired, EXP-007b (PVP) vs EXP-007a (4 phases)** (`../comparisons/EXP-007a_EXP-007b/summary.md`): cross-validation (308 small lesions) — FROC < 20 mm −0.008 (95 % CI −0.047 to +0.035, p 0.79), all −0.006 (p 0.46), AP −0.012 (p 0.17), AUROC −0.009 (p 0.32); at the pass marks < 20 mm 30 vs 20 found only by PVP / only by 4 phases (p 0.20), all 47 vs 33 (p 0.15). Test — FROC < 20 mm +0.033 (p 0.30), all +0.000, AP +0.001, **AUROC −0.020 (CI −0.042 to −0.003, p 0.003)**; at the pass marks < 20 mm 13 vs 4 (p 0.049), all 21 vs 9 (p 0.043).

## 7. What we learned

(EXP-007b) **On 308 small lesions, PVP only finds lesions exactly as well as 4 phases** (no difference on any lesion measure in cross-validation); 4 phases rank patients a little better (significant on test, not in cross-validation). PVP's lower pass mark (0.969) finds more lesions at the pass mark, with more false alarms. (EXP-007a) With 308 small lesions instead of 30, the 4-phase model finds small lesions at FROC 0.694, clearly below the 0.752 that the 85-patient validation suggested: the small validation set was lucky, and earlier small-lesion decisions rested on noise. Five models together are a little better on test than one (+0.018 small, +0.019 all lesions), but not significantly. Pass marks chosen on 673 patients are slightly lower and steadier.

## 8. Next step

Repeat EXP-009's spotter + judge on the cross-validation predictions (CPU); keep the 5-fold set-up for every candidate method (decisions on 308 small lesions).

## 9. Files

<!-- Relative names only, never private paths. Big files stay on the cluster:
predictions -> outputs/experiments/EXP-007/, checkpoints -> checkpoints/EXP-007/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
