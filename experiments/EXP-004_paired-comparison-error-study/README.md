# EXP-004: Paired comparison of EXP-001 to EXP-003 and study of their mistakes (no training)

| Field | Value |
|---|---|
| ID | EXP-004 |
| Owner | data-lead |
| Status | running <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-07 / – |
| Parent experiment | EXP-001 |
| Data | Release v1.1 (843 patients, split 588 / 85 / 170), 1 × 1 × 1 mm grid <!-- say if resampled --> |
| Phases used | NC, AP, PVP, DP <!-- or PVP only, etc. --> |
| Split evaluated | validation + test (paired tests); validation only (error study) |
| Code commit | <!-- git rev-parse --short HEAD --> |
| Job IDs | <!-- SGE job IDs or other cluster IDs --> |

## 1. Question and hypothesis

(1) Are the differences between EXP-001 (ResEnc M), EXP-002 (ResEnc L) and EXP-003 (default U-Net) real? Paired tests on the same patients: bootstrap of the difference over patients (FROC mean < 20 mm and all lesions, AP, patient AUROC) and exact McNemar at each model's pass mark (lesions found / missed). (2) Which lesions are missed and which false alarms appear, and why: size, dataset, tumour type, class, phase registration quality, edge of the liver, lesion contrast. The error study uses validation only, so it can guide the next method without touching the test set.

## 2. What changes compared with the parent

None: no training. New tool `evaluation/compare.py` (paired comparison) and `error_study.py` in this folder; the scorer rules are unchanged.

## 3. Setup

| Item | Value |
|---|---|
| Model / architecture | none (analysis of the saved predictions of EXP-001, EXP-002, EXP-003) |
| Input (phases, patch size, grid) | |
| Loss | |
| Sampling / augmentation | |
| Training (epochs × iterations, batch, optimiser, learning rate) | |
| Seeds | |
| Hardware and time | |
| Config file | `config.yaml` <!-- in this folder --> |

## 4. How to run

```bash
cd <project path>/hope-liver-recurrence-ai
qsub experiments/EXP-004_paired-comparison-error-study/run.sh
```

`evaluation/compare.py` (paired bootstrap 2000 over patients + exact McNemar at each model's pass mark; tested in `evaluation/test_scorer.py`) on validation and test; `error_study.py` (this folder) on validation only. Tested on the login node 7 Dec (compare with 20 resamples: EXP-001 validation reproduced exactly; error study: 127 lesions, 32 false alarms, 3 min, 1.5 GB).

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
predictions -> outputs/experiments/EXP-004/, checkpoints -> checkpoints/EXP-004/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
