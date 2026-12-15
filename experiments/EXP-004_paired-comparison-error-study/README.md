# EXP-004: Paired comparison of EXP-001 to EXP-003 and study of their mistakes (no training)

| Field | Value |
|---|---|
| ID | EXP-004 |
| Owner | data-lead |
| Status | done <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-07 / 2026-12-07 |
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

### Re-scored with scorer 1.3 (14 Dec 2026: lesion targets = cancers only, haemangiomas neutral; patient level unchanged)

Pass marks chosen again on validation / cross-validation by the same rules; the scorer 1.2 tables are kept in `results/scorer1.2/`. The text further down describes the scorer 1.2 results.

Conclusions that changed:
- test, McNemar EXP-001 vs EXP-003 (all) p 0.005 -> 0.052; EXP-002 vs EXP-003 (< 20 mm) p 0.035 -> 0.057; bootstrap AP EXP-001 vs EXP-002 p 0.049 -> 0.055: these three are no longer significant; every other conclusion unchanged; error study redone on the 1.3 statuses (results/error_study.md)


Full tables: `results/paired_comparison.md` (+ `compare.csv`, `mcnemar.csv`) and `results/error_study.md`.

**Paired tests, test set (170 patients, 87 lesions < 20 mm, 296 in all):**

| Comparison | FROC mean < 20 mm: difference (95 % CI), p | Lesions < 20 mm at the pass marks: found only by A / only by B, McNemar p | All lesions FROC mean, p |
|---|---|---|---|
| A = ResEnc M (EXP-001) vs B = default U-Net (EXP-003) | B − A = −0.113 (−0.187 to −0.054), p < 0.001 | 15 / 1, p = 0.001 | −0.046, p = 0.004 |
| A = ResEnc M vs B = ResEnc L (EXP-002) | −0.122 (−0.217 to −0.044), p = 0.001 | 12 / 7, p = 0.36 | −0.027, p = 0.067 |
| A = ResEnc L vs B = default U-Net | +0.008 (−0.066 to +0.086), p = 0.86 | 12 / 3, p = 0.035 | −0.019, p = 0.24 |

Validation (85 patients, 30 lesions < 20 mm): no difference reaches p < 0.05 (e.g. ResEnc M vs default U-Net, < 20 mm FROC −0.048, CI −0.126 to +0.036). Patient AUROC: ResEnc L above the default U-Net on test (+0.029, p = 0.031), other pairs not different.

**Error study, validation (127 lesions; each model at its own pass mark):**

| Group | Missed by ResEnc M | Missed by ResEnc L | Missed by default U-Net | Missed by all three |
|---|---|---|---|---|
| < 20 mm (30) | 9 (30 %) | 9 (30 %) | 13 (43 %) | 7 |
| 20–29 mm (20) | 4 (20 %) | 3 (15 %) | 4 (20 %) | 2 |
| ≥ 30 mm (77) | 7 (9 %) | 7 (9 %) | 8 (10 %) | 5 |
| Faint on PVP, < 20 HU from the liver (75) | 14 (19 %) | 12 (16 %) | 19 (25 %) | 9 |
| 20–50 HU (46) / ≥ 50 HU (5) | 5 (11 %) / 0 | 6 (13 %) / 0 | 5 (11 %) / 0 | 4 / 0 |
| < 50 % inside the automatic liver (9) | 4 (44 %) | 4 (44 %) | 3 (33 %) | 3 |
| Case with a phase flagged (liver Dice < 0.9) (7) | 1 (14 %) | 0 | 2 (29 %) | 0 |
| Haemangiomas (18) | 5 (28 %) | 3 (17 %) | 5 (28 %) | 3 |

False alarms at the pass mark (validation): ResEnc M 14 (10 elsewhere inside the liver, 3 next to a real lesion, 1 outside the liver), ResEnc L 11 (6 next to a real lesion), default U-Net 7.

## 7. What we learned

1. On test, ResEnc M is significantly better than the default U-Net for small lesions (and overall), and better than ResEnc L in small-lesion FROC. With 30 small lesions, validation cannot show these differences; EXP-007 (5-fold cross-validation, ~308 small lesions) is needed for validation-based decisions. ResEnc M stays the baseline: it was also the best on validation, so the choice does not rest on the test set.
2. The misses that matter are small and faint lesions; some are missed by every model. Phase misalignment does not explain them (direction B gets no support). This supports EXP-006 (small-lesion focus) and EXP-005 (does the phase information help).
3. Several tests were run; p-values near 0.05 should be read with care.

## 8. Next step

EXP-005 (PVP only) and EXP-006 (small-lesion sampling). For the paper, the same paired tests will compare the final method with ResEnc M.

## 9. Files

<!-- Relative names only, never private paths. Big files stay on the cluster:
predictions -> outputs/experiments/EXP-004/, checkpoints -> checkpoints/EXP-004/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
