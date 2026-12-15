# Scorer results

Scorer 1.3 (2026-12-14) · cases 85 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 285, TP 96, neutral 29, unverifiable 403

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.654 | 0.769 | 0.846 | 0.846 | 0.846 | 0.846 | 0.846 | 0.808 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 63 | 0.889 | 0.905 | 0.905 | 0.905 | 0.905 | 0.905 | 0.905 | 0.902 |
| <20 | 26 | 0.654 | 0.769 | 0.846 | 0.846 | 0.846 | 0.846 | 0.846 | 0.808 |
| all | 109 | 0.817 | 0.862 | 0.881 | 0.881 | 0.881 | 0.881 | 0.881 | 0.869 |

AP (all lesions): 0.799

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.654 | 0.769 | 0.846 | 0.846 | 0.846 | 0.846 | 0.846 | 0.808 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 63 | 0.889 | 0.905 | 0.905 | 0.905 | 0.905 | 0.905 | 0.905 | 0.902 |
| <20 | 26 | 0.654 | 0.769 | 0.846 | 0.846 | 0.846 | 0.846 | 0.846 | 0.808 |
| all | 109 | 0.817 | 0.862 | 0.881 | 0.881 | 0.881 | 0.881 | 0.881 | 0.869 |

AP (all lesions): 0.800

Patient AUROC: 0.967 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.995672

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.947 (18 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.996 (sensitivity + specificity - 1 = 0.902)
- best specificity while flagging >= 0.95 of cancer patients: 0.996 (sensitivity 0.955, specificity 0.947)

## Operating point: candidates with score >= 0.996715 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 89 / 109 |
| False positives (per case) | 9 (0.106) |
| Recall / precision / F1 | 0.817 / 0.908 / 0.860 |
| Recall, lesions < 20 mm (n = 26) | 0.654 |
| Dice: mean over cases with targets / pooled voxels | 0.768 / 0.847 |
| Dice: mean over found lesions | 0.792 |

Best-F1 threshold on this set: 0.997 (F1 0.860). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.808 | 0.655–0.946 |
| sens_lt20_at_0.5fp | 0.846 | 0.682–0.960 |
| sens_lt20_at_1fp | 0.846 | 0.700–0.962 |
| sens_lt20_at_2fp | 0.846 | 0.700–0.962 |
| froc_mean_all | 0.869 | 0.798–0.929 |
| ap_all | 0.799 | 0.711–0.893 |
| patient_auroc | 0.967 | 0.909–1.000 |
| patient_sensitivity | 0.955 | 0.901–1.000 |
| patient_specificity | 0.947 | 0.824–1.000 |
| recall_at_thr | 0.817 | 0.742–0.900 |
| precision_at_thr | 0.908 | 0.840–0.968 |
| f1_at_thr | 0.860 | 0.802–0.917 |
| dice_case_mean | 0.768 | 0.720–0.813 |
