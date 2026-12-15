# EXP-003: nnU-Net default U-Net (4 phases, official split)

| Field | Value |
|---|---|
| ID | EXP-003 |
| Owner | data-lead |
| Status | done <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-11-30 / 2026-12-01 |
| Parent experiment | EXP-001 |
| Data | Release v1.1 (843 patients, split 588 / 85 / 170), 1 × 1 × 1 mm grid <!-- say if resampled --> |
| Phases used | NC, AP, PVP, DP <!-- or PVP only, etc. --> |
| Split evaluated | validation (85) and test (170), test scored with the pass marks chosen on validation (flow decided 30 Nov 2026) |
| Code commit | <!-- fill in when the run starts: git rev-parse --short HEAD --> |
| Job IDs | recorded in the data lead's local log (kept out of this public repository) |

## 1. Question and hypothesis

How does nnU-Net's original (default) U-Net compare with ResEnc M (EXP-001)? It is the nnU-Net type in the team's detector report (21 Nov: validation FROC mean < 20 mm 0.724), so this run makes our numbers directly comparable with it on the release 1 mm grid.

## 2. What changes compared with the parent

Network only: ResEnc M plans → nnU-Net's default plans (plain U-Net, the original nnU-Net). Same data, preprocessing, split, trainer, epochs and evaluation.

## 3. Setup

| Item | Value |
|---|---|
| Model / architecture | nnU-Net v2.8.1, default `ExperimentPlanner` → plans `nnUNetPlans`, `3d_fullres`, trainer `nnUNetTrainer` (defaults) |
| Input (phases, patch size, grid) | 4 channels NC, AP, PVP, DP (missing phase = all-zero image); patch and batch planned by nnU-Net (printed by `experiments/nnunet_plan.sh`); release 1 mm grid; reuses the preprocessed data of EXP-001 (`nnUNetPlans_3d_fullres`) |
| Loss | nnU-Net default (Dice + cross entropy, deep supervision); ignore label 3 not trained on |
| Sampling / augmentation | nnU-Net default |
| Training (epochs × iterations, batch, optimiser, learning rate) | 1,000 × 250, batch from the plans, SGD (Nesterov 0.99), poly learning rate from 0.01; fold 0 = official split (train 588, val 85) |
| Seeds | nnU-Net default (single run) |
| Hardware and time | 1 GPU (A6000, 48 GB), host RAM 48 GB, 8 augmentation workers; ~1 day (estimate) |
| Config file | nnU-Net plans `nnUNetPlans.json` in `processed/nnunet/nnUNet_preprocessed/Dataset501_HOPELiverV11/` (made by `experiments/nnunet_plan.sh`) |

## 4. How to run

```bash
cd <project path>/hope-liver-recurrence-ai
qsub -N hope_run_exp003 -hold_jid hope_nnunet_plan experiments/nnunet_run.sh EXP-003 nnUNetPlans
qsub -N hope_eval_exp003 -hold_jid hope_run_exp003 experiments/nnunet_evaluate.sh EXP-003 nnUNetPlans
```

`nnunet_run.sh`: training (resumable: resubmit the same line), validation, test predictions. `nnunet_evaluate.sh`: pass marks on validation, scoring of validation and test, small tables into `results/`, probability files removed afterwards.

## 5. Evaluation

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 26 Nov 2026)** | **Lesion level: every lesion numbered in `lesion_instances.nii.gz`, i.e. malignant (class 1) and haemangioma (class 2), as released. Ignore regions (class 3) are neutral: a detection on them is neither a hit nor a false alarm. Patient level: malignant diagnosis vs others (haemangioma patients and controls are negatives).** <!-- If this experiment adds a "malignant only" line, label those numbers clearly. --> |
| Evaluation code and version | HOPE shared scorer `evaluation/scorer.py` 1.2 via `experiments/nnunet_evaluate.sh`: pass marks chosen on validation (lesion: best F1; patient: best specificity while flagging ≥ 95 % of cancer patients), then validation and test scored with them |
| Lesion matching rule (fixed team rule, 26 Nov 2026) | A candidate hits a lesion when their 3D masks have IoU ≥ 0.1, matched one-to-one (extra candidates on a found lesion are false positives) |
| FROC points | 1/8, 1/4, 1/2, 1, 2, 4, 8 false positives per case |
| Size strata | < 20 mm (< 10 mm merged, Plan v2 rule), 20–29 mm, >= 30 mm |
| Ignore regions | class 3 never counted as true or false positive |

## 6. Results

### Re-scored with scorer 1.3 (14 Dec 2026: lesion targets = cancers only, haemangiomas neutral; patient level unchanged)

Pass marks chosen again on validation / cross-validation by the same rules; the scorer 1.2 tables are kept in `results/scorer1.2/`. The text further down describes the scorer 1.2 results.

| Run, set | FROC < 20 mm (1.2 → 1.3) | FROC all | AP | Patient AUROC | Found / targets (1.2 → 1.3) |
|---|---|---|---|---|---|
| EXP-003 validation | 0.705 → 0.698 | 0.859 → 0.856 | 0.858 → 0.853 | 0.990 → 0.990 | 102 / 127 → 88 / 109 |
| EXP-003 test | 0.650 → 0.630 | 0.813 → 0.803 | 0.798 → 0.782 | 0.962 → 0.962 | 224 / 296 → 191 / 257 |

Conclusions that changed:
- test at the pass mark EXP-001 vs EXP-003 (all) p 0.005 -> 0.052 and EXP-002 vs EXP-003 (< 20 mm) p 0.035 -> 0.057: borderline, no longer significant; FROC < 20 mm EXP-001 > EXP-003 stays significant


Scorer 1.2; pass marks chosen on validation (lesion 0.9926 = best F1, patient 0.9975 = best specificity at ≥ 95 % sensitivity), then used unchanged on test. Full tables: `results/{val,test}_summary.md`. Training 18.6 h (66.8 s per epoch); plans: PlainConvUNet, patch 112 × 128 × 160, batch 2.

| Metric | Validation (85) | Test (170) | EXP-001 ResEnc M, test |
|---|---|---|---|
| FROC mean, lesions < 20 mm (30 / 87 lesions) | 0.705 | 0.650 (0.525–0.772) | 0.764 (0.648–0.876) |
| Sensitivity < 20 mm at 0.5 / 1 / 2 FP per case | 0.700 / 0.700 / 0.700 | 0.655 / 0.667 / 0.678 | 0.770 / 0.782 / 0.805 |
| FROC mean 20–29 / ≥ 30 mm / all | 0.843 / 0.924 / 0.859 | 0.792 / 0.912 / 0.813 | 0.906 / 0.895 / 0.859 |
| AP, all lesions | 0.858 | 0.798 | 0.852 |
| Patient AUROC | 0.990 | 0.962 | 0.968 |
| Patient sensitivity / specificity at the pass mark | 0.955 / 0.947 | 0.985 / 0.806 | 0.933 / 0.917 |
| Lesions at the pass mark: found, recall / precision / F1 | 102 / 127: 0.803 / 0.936 / 0.864 | 224 / 296: 0.757 / 0.882 / 0.815 | 0.814 / 0.913 / 0.861 |
| Dice (mean over cases with lesions) | 0.776 | 0.765 | 0.773 |

Pictures (found / missed / false alarms): validation 102 / 25 / 7, test 224 / 72 / 30 (`outputs/experiments/EXP-003/pictures/`).

## 7. What we learned

The classic nnU-Net reproduces the team's earlier nnU-Net numbers on the same patients (teammate's report: validation < 20 mm FROC mean 0.724, test 0.650; ours 0.705 and 0.650), which supports our data, runner and scorer. ResEnc M (EXP-001) is clearly better for small lesions on validation and test (test < 20 mm 0.764 vs 0.650), with similar results for large lesions: the residual-encoder network is the better baseline. A paired test on the same patients (bootstrap of the difference, McNemar at the pass mark) is still to be added before claiming the difference.

## 8. Next step

Compare with EXP-002 (ResEnc L) when it finishes; add a paired comparison to the scorer tools.

## 9. Files

<!-- Relative names only, never private paths. Big files stay on the cluster:
predictions -> outputs/experiments/EXP-003/, checkpoints -> checkpoints/EXP-003/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
