# EXP-002: nnU-Net ResEnc L (4 phases, official split)

| Field | Value |
|---|---|
| ID | EXP-002 |
| Owner | data-lead |
| Status | done <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-11-30 / 2026-12-07 |
| Parent experiment | EXP-001 |
| Data | Release v1.1 (843 patients, split 588 / 85 / 170), 1 × 1 × 1 mm grid <!-- say if resampled --> |
| Phases used | NC, AP, PVP, DP <!-- or PVP only, etc. --> |
| Split evaluated | validation (85) and test (170), test scored with the pass marks chosen on validation (flow decided 30 Nov 2026) |
| Code commit | <!-- fill in when the run starts: git rev-parse --short HEAD --> |
| Job IDs | recorded in the data lead's local log (kept out of this public repository) |

## 1. Question and hypothesis

Does the larger residual-encoder nnU-Net (ResEnc L, planned for ~24 GB of GPU memory) find more lesions, especially small ones (10–19 mm), than ResEnc M (EXP-001)? nnU-Net's authors recommend L as the stronger default on large GPUs ("nnU-Net Revisited", MICCAI 2024). Expectation: equal or slightly better, at about 2–3× the training time.

## 2. What changes compared with the parent

Network size only: ResEnc M plans → ResEnc L plans (deeper / wider encoder, larger patch chosen by nnU-Net). Same data, preprocessing, split, trainer, epochs and evaluation.

## 3. Setup

| Item | Value |
|---|---|
| Model / architecture | nnU-Net v2.8.1, `nnUNetPlannerResEncL` → plans `nnUNetResEncUNetLPlans`, `3d_fullres`, trainer `nnUNetTrainer` (defaults) |
| Input (phases, patch size, grid) | 4 channels NC, AP, PVP, DP (missing phase = all-zero image); patch and batch planned by nnU-Net (printed by `experiments/nnunet_plan.sh`); release 1 mm grid; reuses the preprocessed data of EXP-001 (`nnUNetPlans_3d_fullres`) |
| Loss | nnU-Net default (Dice + cross entropy, deep supervision); ignore label 3 not trained on |
| Sampling / augmentation | nnU-Net default |
| Training (epochs × iterations, batch, optimiser, learning rate) | 1,000 × 250, batch from the plans, SGD (Nesterov 0.99), poly learning rate from 0.01; fold 0 = official split (train 588, val 85) |
| Seeds | nnU-Net default (single run) |
| Hardware and time | 1 GPU (A6000, 48 GB), host RAM 48 GB, 8 augmentation workers; ~2–3 days (estimate; to be read from the first epochs) |
| Config file | nnU-Net plans `nnUNetResEncUNetLPlans.json` in `processed/nnunet/nnUNet_preprocessed/Dataset501_HOPELiverV11/` (made by `experiments/nnunet_plan.sh`) |

## 4. How to run

```bash
cd <project path>/hope-liver-recurrence-ai
qsub -N hope_run_exp002 -hold_jid hope_nnunet_plan experiments/nnunet_run.sh EXP-002 nnUNetResEncUNetLPlans
qsub -N hope_eval_exp002 -hold_jid hope_run_exp002 experiments/nnunet_evaluate.sh EXP-002 nnUNetResEncUNetLPlans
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
| EXP-002 validation | 0.719 → 0.725 | 0.858 → 0.856 | 0.848 → 0.844 | 0.995 → 0.995 | 108 / 127 → 92 / 109 |
| EXP-002 test | 0.642 → 0.630 | 0.832 → 0.824 | 0.821 → 0.811 | 0.991 → 0.991 | 241 / 296 → 205 / 257 |

Conclusions that changed:
- test AP EXP-002 - EXP-001 -0.030: p 0.049 -> 0.055; at the pass mark vs EXP-003 (< 20 mm) p 0.035 -> 0.057: both no longer significant


Scorer 1.2; pass marks chosen on validation (lesion 0.9672 = best F1, patient 0.9980 = best specificity at ≥ 95 % sensitivity), then used unchanged on test. Training 1,000 epochs in about 2.6 days (243 s per epoch); plans: ResidualEncoderUNet, patch 160 × 192 × 224, batch 2. The first test prediction (3 Dec) failed on a faulty GPU node (CUDA driver initialisation); the second (5 Dec) was stopped by a UCL storage fault; the third (7 Dec) ran in 19 min on an A6000. Full tables: `results/{val,test}_summary.md`.

| Metric | Validation (85) | Test (170) | EXP-001 ResEnc M, test | EXP-003 default U-Net, test |
|---|---|---|---|---|
| FROC mean, lesions < 20 mm (30 / 87 lesions) | 0.719 (0.540–0.900) | 0.642 (0.501–0.779) | 0.764 (0.648–0.876) | 0.650 (0.525–0.772) |
| Sensitivity < 20 mm at 0.5 / 1 / 2 FP per case | 0.733 / 0.733 / 0.733 | 0.644 / 0.644 / 0.667 | 0.770 / 0.782 / 0.805 | 0.655 / 0.667 / 0.678 |
| FROC mean 20–29 / ≥ 30 mm / all | 0.850 / 0.915 / 0.858 | 0.862 / 0.929 / 0.832 | 0.906 / 0.895 / 0.859 | 0.792 / 0.912 / 0.813 |
| AP, all lesions | 0.848 | 0.821 | 0.852 | 0.798 |
| Patient AUROC | 0.995 | 0.991 | 0.968 | 0.962 |
| Patient sensitivity / specificity at the pass mark | 0.955 / 0.947 | 0.985 / 0.917 | 0.933 / 0.917 | 0.985 / 0.806 |
| Lesions at the pass mark: found, recall / precision / F1 | 108 / 127: 0.850 / 0.908 / 0.878 | 241 / 296: 0.814 / 0.903 / 0.856 | 241 / 296: 0.814 / 0.913 / 0.861 | 224 / 296: 0.757 / 0.882 / 0.815 |
| Dice (mean over cases with lesions) | 0.793 | 0.767 | 0.773 | 0.765 |

Pictures (found / missed / false alarms): validation 108 / 19 / 11, test 241 / 55 / 26 (`outputs/experiments/EXP-002/pictures/`).

## 7. What we learned

The larger residual-encoder network did not find more small lesions: on test its < 20 mm FROC mean (0.642) is close to the default U-Net (0.650) and below ResEnc M (0.764); on validation it is between the two (0.719). It is slightly better for large lesions and has the best patient-level ranking (AUROC 0.991). Possible reason (not tested): its patch (160 × 192 × 224) covers most of a liver crop (median 187 × 209 × 239), so the lesion-centred half of the patches no longer focuses the network on small lesions. Training took 2.6× longer than ResEnc M. ResEnc M stays the baseline; paired tests between the three models are still to be added.

## 8. Next step

Paired comparison of EXP-001 / EXP-002 / EXP-003 on the same patients; small-lesion method experiments start from ResEnc M.

## 9. Files

<!-- Relative names only, never private paths. Big files stay on the cluster:
predictions -> outputs/experiments/EXP-002/, checkpoints -> checkpoints/EXP-002/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
