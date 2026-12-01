# EXP-002: nnU-Net ResEnc L (4 phases, official split)

| Field | Value |
|---|---|
| ID | EXP-002 |
| Owner | data-lead |
| Status | running <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-11-30 / – |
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
predictions -> outputs/experiments/EXP-002/, checkpoints -> checkpoints/EXP-002/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
