# EXP-005: nnU-Net ResEnc M, portal-venous phase only

| Field | Value |
|---|---|
| ID | EXP-005 |
| Owner | data-lead |
| Status | done <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-07 / – |
| Parent experiment | EXP-001 |
| Data | Release v1.1 (843 patients, split 588 / 85 / 170), 1 × 1 × 1 mm grid <!-- say if resampled --> |
| Phases used | NC, AP, PVP, DP <!-- or PVP only, etc. --> |
| Split evaluated | validation + test |
| Code commit | <!-- git rev-parse --short HEAD --> |
| Job IDs | <!-- SGE job IDs or other cluster IDs --> |

## 1. Question and hypothesis

Do the NC / AP / DP phases help, especially for small lesions? Train ResEnc M with the portal-venous phase only. The team's detector report found PVP-only as good for small lesions; our paper claims a multi-phase benefit. A PVP-only model can also be used on CancerVerse (one phase per visit).

## 2. What changes compared with the parent

Input channels only: NC + AP + PVP + DP → PVP (new nnU-Net dataset with 1 channel; same split, trainer, epochs, evaluation).

## 3. Setup

| Item | Value |
|---|---|
| Model / architecture | nnU-Net v2.8.1 ResEnc M (`nnUNetPlannerResEncM` → `nnUNetResEncUNetMPlans`), `3d_fullres`, `nnUNetTrainer` (as EXP-001) |
| Input (phases, patch size, grid) | 1 channel: PVP only (`Dataset502_HOPELiverV11PVP`, made 8 Dec by `data_pipeline/export/nnunet_export.py --phases pvp`: 673 + 170 links to `image_pvp.nii.gz`, same split as Dataset501; PVP exists in every v1.1 case, no zero fill); release 1 mm grid |
| Loss | nnU-Net default (Dice + cross entropy, deep supervision); ignore label 3 not trained on |
| Sampling / augmentation | nnU-Net default |
| Training (epochs × iterations, batch, optimiser, learning rate) | 1,000 × 250, batch 2 (ResEnc M plans: patch 112 × 128 × 160), SGD Nesterov 0.99, poly learning rate from 0.01; fold 0 = official split (train 588, val 85) |
| Seeds | nnU-Net default (single run) |
| Hardware and time | 1 GPU with ≥ 40 GB (A6000 / A40 / L40S / RTX 6000 Ada / RTX 8000 / A100 / H100), 48 GB RAM; ~1 day on an A6000 |
| Config file | plans `nnUNetResEncUNetMPlans.json` in `processed/nnunet/nnUNet_preprocessed/Dataset502_HOPELiverV11PVP/` |

## 4. How to run

```bash
cd <project path>/hope-liver-recurrence-ai
qsub -N hope_pre502 data_pipeline/jobs/nnunet_preprocess.sh 502
qsub -N hope_run_exp005 -hold_jid hope_pre502 -l 'gpu=true,gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100' experiments/nnunet_run.sh EXP-005 nnUNetResEncUNetMPlans nnUNetTrainer 502
qsub -N hope_eval_exp005 -hold_jid hope_run_exp005 experiments/nnunet_evaluate.sh EXP-005 nnUNetResEncUNetMPlans nnUNetTrainer 502
```

Preprocessing plans ResEnc M for the 1-channel dataset and writes PREPROCESS_DONE; the run refuses to start without it. The evaluation (pass marks on validation, scoring of validation and test, pictures) is `experiments/nnunet_evaluate.sh`, as for EXP-001 to EXP-003.

## 5. Evaluation

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 26 Nov 2026)** | **Lesion level: every lesion numbered in `lesion_instances.nii.gz`, i.e. malignant (class 1) and haemangioma (class 2), as released. Ignore regions (class 3) are neutral: a detection on them is neither a hit nor a false alarm. Patient level: malignant diagnosis vs others (haemangioma patients and controls are negatives).** <!-- If this experiment adds a "malignant only" line, label those numbers clearly. --> |
| Evaluation code and version | HOPE shared scorer `evaluation/scorer.py` 1.2 via `experiments/nnunet_evaluate.sh` (pass marks on validation: lesion best F1, patient ≥ 95 % sensitivity) |
| Lesion matching rule (fixed team rule, 26 Nov 2026) | A candidate hits a lesion when their 3D masks have IoU ≥ 0.1, matched one-to-one (extra candidates on a found lesion are false positives) |
| FROC points | 1/8, 1/4, 1/2, 1, 2, 4, 8 false positives per case |
| Size strata | < 20 mm (< 10 mm merged, Plan v2 rule), 20–29 mm, >= 30 mm |
| Ignore regions | class 3 never counted as true or false positive |

## 6. Results

### Re-scored with scorer 1.3 (14 Dec 2026: lesion targets = cancers only, haemangiomas neutral; patient level unchanged)

Pass marks chosen again on validation / cross-validation by the same rules; the scorer 1.2 tables are kept in `results/scorer1.2/`. The text further down describes the scorer 1.2 results.

| Run, set | FROC < 20 mm (1.2 → 1.3) | FROC all | AP | Patient AUROC | Found / targets (1.2 → 1.3) |
|---|---|---|---|---|---|
| EXP-005 validation | 0.752 → 0.808 | 0.867 → 0.869 | 0.831 → 0.799 | 0.967 → 0.967 | 102 / 127 → 89 / 109 |
| EXP-005 test | 0.788 → 0.782 | 0.862 → 0.848 | 0.834 → 0.792 | 0.933 → 0.933 | 223 / 296 → 192 / 257 |

Conclusions that changed:
- test, McNemar vs EXP-001: 13 vs 3 small (p 0.021) -> 8 vs 3 (p 0.23); all 27 vs 9 (p 0.004) -> 19 vs 9 (p 0.087): the PVP-only model no longer finds significantly fewer test lesions at its pass mark; patient AUROC -0.036 (p 0.013) unchanged
- vs EXP-006: test McNemar < 20 mm 3 vs 12 (p 0.035) -> 3 vs 9 (p 0.146) not significant; validation all 1 vs 8 (p 0.039) and validation AP +0.071 for EXP-006 (p 0.049) now significant


Scorer 1.2, pass marks from validation; full tables `results/{val,test}_summary.md`, numbers in `../tracker.csv`; pictures in `outputs/experiments/EXP-005/pictures/`.

## 7. What we learned

PVP only matches or beats 4 phases on small lesions (test < 20 mm FROC mean 0.788 vs 0.764 for EXP-001; at 1 FP 0.816 vs 0.782; validation 0.752 = 0.752) but loses at patient level (test AUROC 0.933 vs 0.968) and in AP (0.834 vs 0.852). The extra phases seem to help tell cancer from benign, not to find small lesions.

PVP only finds small lesions about as well as 4 phases when all false-alarm levels are compared, but this is not a real gain, and it is significantly worse at patient level and at its pass mark. **Paired tests vs EXP-001** (`../comparisons/EXP-001_EXP-005_EXP-006/summary.md`; bootstrap 2000 over patients, exact McNemar at each model's pass mark). Test: FROC mean < 20 mm +0.025 (95 % CI −0.041 to +0.085, p 0.59), at 1 FP +0.034 (p 0.55), all lesions +0.003 (p 0.96), AP −0.018 (p 0.38), **patient AUROC −0.036 (CI −0.077 to −0.004, p 0.013)**; at the pass marks (EXP-001 0.9875, EXP-005 0.9967) **lesions found only by EXP-001 / only by EXP-005: < 20 mm 13 / 3 (p 0.021), all 27 / 9 (p 0.004)** — EXP-005's pass mark is stricter (test: 223 found, 16 false alarms vs 241 and 23). Validation: nothing significant (30 small lesions). Reading: the extra phases help to decide (cancer patient or not) more than to find; a single PVP model is not enough on its own, but a PVP model can use single-phase data (CancerVerse).

## 8. Next step

Done 9 Dec (above). Next: EXP-007 (5-fold cross-validation, to decide between close models on ~300 small lesions instead of 30) and EXP-009 (phase roles: PVP finds, 4 phases decide); plan in the project notes of 9 Dec.

## 9. Files

<!-- Relative names only, never private paths. Big files stay on the cluster:
predictions -> outputs/experiments/EXP-005/, checkpoints -> checkpoints/EXP-005/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
