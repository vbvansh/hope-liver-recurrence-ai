# EXP-001: nnU-Net ResEnc M baseline (4 phases, official split)

| Field | Value |
|---|---|
| ID | EXP-001 |
| Owner | data-lead |
| Status | done <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-11-27 / 2026-11-28 |
| Parent experiment | none (first experiment; the reference for every later gain) |
| Data | Release v1.1 (843 patients, split 588 / 85 / 170), 1 × 1 × 1 mm grid as released (no resampling) |
| Phases used | NC, AP, PVP, DP as 4 input channels; a phase missing in the release (3 train/val, 2 test cases) = all-zero image (team default, PLAN.md open item 6) |
| Split evaluated | validation (85 cases) and, since 2026-11-30, test (170) with the pass marks chosen on validation |
| Code commit | d277d87 (scorer 1.0: 30e1952) |
| Job IDs | recorded in the data lead's local log (job IDs are kept out of this public repository) |

## 1. Question and hypothesis

How well does a properly tuned, standard nnU-Net find liver lesions on our release, especially small ones (10–19 mm)? Reviewers expect this baseline in every paper, and every later method is compared with it. No hypothesis beyond "a strong, reproducible reference"; The team's detector report (21 Nov) gives nnU-Net test FROC mean < 20 mm 0.650 on its own grid and settings, so a similar order of magnitude is expected.

## 2. What changes compared with the parent

None: first experiment. Settings follow nnU-Net's current recommendation (residual-encoder "M" plans), chosen by the data lead on 27 Nov 2026.

## 3. Setup

| Item | Value |
|---|---|
| Model / architecture | nnU-Net v2.8.1, `nnUNetPlannerResEncM` → plans `nnUNetResEncUNetMPlans`, configuration `3d_fullres`, trainer `nnUNetTrainer` (defaults) |
| Input (phases, patch size, grid) | 4 channels (NC, AP, PVP, DP, each "CT" normalisation); patch 112 × 128 × 160 voxels (1 mm), **batch size 2**, planned by nnU-Net; release 1 mm grid; network: residual-encoder U-Net, 6 stages, 32–320 features |
| Labels | 0 background, 1 malignant, 2 haemangioma, 3 = nnU-Net ignore label (not trained on) |
| Loss | nnU-Net default (Dice + cross entropy, deep supervision) |
| Sampling / augmentation | nnU-Net default |
| Training | nnU-Net default: 1,000 epochs × 250 iterations; fold 0 = the official split (`splits_final.json`: train 588, val 85) |
| Seeds | nnU-Net default (single run) |
| Hardware and time | 1 GPU (A6000, 48 GB), host RAM 48 GB, 8 data-augmentation workers, `torch.compile` off (old compiler toolchain on the cluster); training 23.5 h (about 80 s per epoch) + validation of 85 cases with test-time mirroring; mixed precision |
| Data on disk | raw = links to the release (`processed/nnunet/nnUNet_raw/Dataset501_HOPELiverV11`, made by `data_pipeline/export/nnunet_export.py`); preprocessed 30 GB (`processed/nnunet/nnUNet_preprocessed`, data in `nnUNetPlans_3d_fullres/`) |

## 4. How to run

```bash
cd <project path>/hope-liver-recurrence-ai
qsub data_pipeline/jobs/nnunet_smoke_test.sh                                     # 0: 4-case test, ~15-30 min (GPU)
qsub -hold_jid hope_nnunet_smoke data_pipeline/jobs/nnunet_preprocess.sh          # 1: preprocessing, ~1-2 h (CPU)
qsub -hold_jid hope_nnunet_pre experiments/EXP-001_nnunet-resenc-m-baseline/train.sh   # 2: training, ~1.5-3 days (GPU)
qsub -hold_jid hope_exp001_train experiments/EXP-001_nnunet-resenc-m-baseline/score.sh # 3: scoring, ~10-30 min (CPU)
```

Each job checks that the previous one succeeded (`SMOKE_DONE`, `PREPROCESS_DONE`, `TRAIN_DONE`) and stops at once otherwise. Training is resumable: resubmit `train.sh` and it continues from the last checkpoint (every 50 epochs).

## 5. Evaluation

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 26 Nov 2026)** | **Lesion level: every lesion numbered in `lesion_instances.nii.gz`, i.e. malignant (class 1) and haemangioma (class 2), as released. Ignore regions (class 3) are neutral: a detection on them is neither a hit nor a false alarm. Patient level: malignant diagnosis vs others (haemangioma patients and controls are negatives).** |
| Evaluation code and version | HOPE shared scorer `evaluation/scorer.py` 1.1 (2026-11-30; first scored with 1.0); candidates from nnU-Net probabilities with `evaluation/candidates_from_nnunet.py` (lesion probability = malignant + haemangioma; components at 0.5 / 0.2 / 0.05 / 0.01 / 0.002, ≥ 15 voxels, non-overlapping; score = highest probability; patient score = highest malignant probability inside the candidates) |
| Lesion matching rule (fixed team rule, 26 Nov 2026) | A candidate hits a lesion when their 3D masks have IoU ≥ 0.1, matched one-to-one (extra candidates on a found lesion are false positives) |
| FROC points | 1/8, 1/4, 1/2, 1, 2, 4, 8 false positives per case |
| Size strata | < 20 mm (< 10 mm merged, Plan v2 rule), 20–29 mm, >= 30 mm |
| Ignore regions | class 3 never counted as true or false positive |
| Plan v2 "unverifiable" rule | Reported both ways (main: off) |

## 6. Results

### Re-scored with scorer 1.3 (14 Dec 2026: lesion targets = cancers only, haemangiomas neutral; patient level unchanged)

Pass marks chosen again on validation / cross-validation by the same rules; the scorer 1.2 tables are kept in `results/scorer1.2/`. The text further down describes the scorer 1.2 results.

| Run, set | FROC < 20 mm (1.2 → 1.3) | FROC all | AP | Patient AUROC | Found / targets (1.2 → 1.3) |
|---|---|---|---|---|---|
| EXP-001 validation | 0.752 → 0.758 | 0.872 → 0.879 | 0.864 → 0.867 | 0.994 → 0.994 | 107 / 127 → 92 / 109 |
| EXP-001 test | 0.763 → 0.740 | 0.859 → 0.853 | 0.852 → 0.842 | 0.968 → 0.968 | 241 / 296 → 202 / 257 |

Conclusions that changed:
- test, at the pass marks (McNemar) EXP-001 vs EXP-005: small lesions found only by one 13 vs 3 (p 0.021) -> 8 vs 3 (p 0.23); all 27 vs 9 (p 0.004) -> 19 vs 9 (p 0.087): no longer significant (much of the old gap was haemangiomas)
- EXP-004 tests vs EXP-003 at the pass mark (all lesions): p 0.005 -> 0.052 (borderline); the FROC differences keep their significance


Validation, 85 patients, 127 lesions (classes 1 + 2), scorer 1.2, main mode ("unverifiable" rule off). Full tables: `results/summary.md`, `metrics.csv`, `froc.csv`.

| Metric | Value (95 % bootstrap CI) |
|---|---|
| FROC mean, lesions < 20 mm (30 lesions, all 10–19 mm) | **0.752** (0.594–0.924) |
| Sensitivity < 20 mm at 0.5 / 1 / 2 FP per case | 0.767 (0.606–0.950) / 0.767 (0.606–0.950) / 0.800 (0.630–0.958) |
| FROC mean, all lesions | 0.872 (0.809–0.937) |
| AP, all lesions | 0.864 (0.800–0.930) |
| Patient AUROC (malignancy score) | 0.994 (0.981–1.000) |
| Patient decision at 0.5: sensitivity / specificity | 1.000 (66 / 66) / 0.684 (13 / 19); pass marks chosen on validation by the team rules (30 Nov): lesion best F1 = 0.988, patient ≥ 95 % sensitivity = 0.999 (sensitivity 0.955, specificity 0.947) |
| At confidence ≥ 0.5: recall / precision / F1 | 0.882 (0.821–0.944) / 0.651 (0.543–0.757) / 0.749 (0.667–0.823); 0.71 false positives per case |
| Dice at ≥ 0.5 (mean over the 76 cases with lesions / pooled / found lesions) | 0.788 (0.757–0.817) / 0.888 / 0.765 |

| Lesion size | Lesions | Sensitivity at 1/8 FP | at 1 FP | at 8 FP | FROC mean |
|---|---|---|---|---|---|
| 10–19 mm | 30 | 0.600 | 0.767 | 0.800 | 0.752 |
| 20–29 mm | 20 | 0.800 | 0.900 | 0.900 | 0.886 |
| ≥ 30 mm | 77 | 0.883 | 0.922 | 0.922 | 0.915 |

Candidates (all thresholds together): 113 hits, 283 false positives, 1 duplicate, 289 "unverifiable" (unmatched < 10 mm on MCT-LTDiag; false positives in the main mode), 13 neutral (on ignore regions). 14 of the 127 lesions are never found (6 < 20 mm, 2 of 20–29 mm, 6 ≥ 30 mm). With the "unverifiable" rule on: FROC mean < 20 mm 0.767, all lesions 0.877, AP 0.866.

**Test set (170 patients, 296 lesions; first opened 2026-11-30 under the flow decided that day; pass marks chosen on validation: lesion 0.9875 = best F1, patient 0.9986 = best specificity at ≥ 95 % sensitivity; full tables `results/test_summary.md`):**

| Metric | Validation (85) | Test (170) |
|---|---|---|
| FROC mean, lesions < 20 mm (30 / 87 lesions) | 0.752 | 0.764 |
| Sensitivity < 20 mm at 0.5 / 1 / 2 FP per case | 0.767 / 0.767 / 0.800 | 0.770 / 0.782 / 0.805 |
| FROC mean 20–29 / ≥ 30 mm / all | 0.886 / 0.915 / 0.872 | 0.906 / 0.895 / 0.859 |
| AP, all lesions | 0.864 | 0.852 |
| Patient AUROC | 0.994 | 0.968 |
| Patient sensitivity / specificity at 0.9986 | 0.955 / 0.947 | 0.933 (125 / 134) / 0.917 (33 / 36) |
| Lesions at 0.9875: recall / precision / F1 | 0.843 / 0.884 / 0.863 | 0.814 (241 / 296) / 0.913 / 0.861 (0.14 false positives per case) |
| Dice at 0.9875 (mean over cases with lesions) | 0.785 | 0.773 |

Test lesion counts equal the teammate's report (87 / 55 / 154 / 296). His nnU-Net on test (1 × 1 × 2 mm grid, plain U-Net, his liver-mask rule): < 20 mm FROC mean 0.650, sensitivity at 2 FP 0.713, patient AUROC 0.975.

## 7. What we learned

nnU-Net ResEnc M is a strong reference: about 9 in 10 lesions ≥ 20 mm are found at 1 false positive per case, and 3 in 4 lesions of 10–19 mm. The small-lesion number rests on only 30 lesions, so its confidence interval is wide (0.59–0.92); a new method needs a clear gain to show a difference on validation. **Patient AUROC:** with scorer 1.0 it was 0.723, because the patient score was the highest candidate score (malignant + haemangioma probability), so haemangioma patients scored as cancer (malignant vs haemangioma 0.485). Scorer 1.1 uses the malignant probability: 0.994 (vs haemangioma 1.0, vs controls 0.988). **Cross-check:** the teammate's report (21 Nov, section 4.2) scores his nnU-Net on the same 85 patients with the same lesion counts (30 / 20 / 77 / 127): FROC mean < 20 mm 0.724, 20–29 0.843, ≥ 30 0.896, all 0.847, AP 0.843, patient AUROC 0.986 (his rules differ slightly: candidates must touch the release liver mask; 1 × 1 × 2 mm grid). Ours is close and slightly higher. The best-F1 threshold on validation is 0.988 (F1 0.863): this model's scores crowd near 1. Keep as the baseline.

## 8. Next step

Done 30 Nov: scorer 1.1 and re-score. Next: agree the three rule differences with the teammate (liver-mask filter, grid, validation set), study this model's misses (EXP-002), then method experiments compared with this baseline on the same patients.

## 9. Files

Raw links and preprocessed data: `processed/nnunet/` (shared by all nnU-Net experiments on release v1.1). Model, logs, validation predictions: `checkpoints/EXP-001/nnUNet_results/Dataset501_HOPELiverV11/nnUNetTrainer__nnUNetResEncUNetMPlans__3d_fullres/fold_0/`. Candidates and full scorer output (with case ids): `outputs/experiments/EXP-001/`. Small result tables: `results/` in this folder.

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
