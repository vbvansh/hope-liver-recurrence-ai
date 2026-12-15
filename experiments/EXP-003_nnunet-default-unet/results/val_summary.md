# Scorer results

Scorer 1.3 (2026-12-14) · cases 85 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 309, TP 96, neutral 30, unverifiable 507

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.615 | 0.654 | 0.692 | 0.692 | 0.692 | 0.769 | 0.769 | 0.698 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 63 | 0.905 | 0.921 | 0.921 | 0.921 | 0.937 | 0.937 | 0.937 | 0.925 |
| <20 | 26 | 0.615 | 0.654 | 0.692 | 0.692 | 0.692 | 0.769 | 0.769 | 0.698 |
| all | 109 | 0.817 | 0.844 | 0.853 | 0.853 | 0.862 | 0.881 | 0.881 | 0.856 |

AP (all lesions): 0.853

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.615 | 0.692 | 0.692 | 0.731 | 0.769 | 0.769 | 0.769 | 0.720 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 63 | 0.905 | 0.921 | 0.921 | 0.937 | 0.937 | 0.937 | 0.937 | 0.927 |
| <20 | 26 | 0.615 | 0.692 | 0.692 | 0.731 | 0.769 | 0.769 | 0.769 | 0.720 |
| all | 109 | 0.817 | 0.853 | 0.853 | 0.872 | 0.881 | 0.881 | 0.881 | 0.862 |

AP (all lesions): 0.858

Patient AUROC: 0.990 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.997516

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.947 (18 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.997 (sensitivity + specificity - 1 = 0.932)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.947)

## Operating point: candidates with score >= 0.995954 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 88 / 109 |
| False positives (per case) | 5 (0.059) |
| Recall / precision / F1 | 0.807 / 0.946 / 0.871 |
| Recall, lesions < 20 mm (n = 26) | 0.615 |
| Dice: mean over cases with targets / pooled voxels | 0.763 / 0.840 |
| Dice: mean over found lesions | 0.768 |

Best-F1 threshold on this set: 0.996 (F1 0.871). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.698 | 0.532–0.888 |
| sens_lt20_at_0.5fp | 0.692 | 0.500–0.909 |
| sens_lt20_at_1fp | 0.692 | 0.500–0.909 |
| sens_lt20_at_2fp | 0.692 | 0.531–0.931 |
| froc_mean_all | 0.856 | 0.780–0.936 |
| ap_all | 0.853 | 0.778–0.931 |
| patient_auroc | 0.990 | 0.969–1.000 |
| patient_sensitivity | 0.955 | 0.898–1.000 |
| patient_specificity | 0.947 | 0.824–1.000 |
| recall_at_thr | 0.807 | 0.732–0.894 |
| precision_at_thr | 0.946 | 0.904–0.988 |
| f1_at_thr | 0.871 | 0.825–0.925 |
| dice_case_mean | 0.763 | 0.718–0.800 |
