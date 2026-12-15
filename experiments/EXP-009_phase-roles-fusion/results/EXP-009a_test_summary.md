# Scorer results

Scorer 1.3 (2026-12-14) · cases 170 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 588, FP_duplicate 3, TP 225, neutral 73, unverifiable 547

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.603 | 0.718 | 0.756 | 0.808 | 0.833 | 0.846 | 0.846 | 0.773 |
| 20-29 | 50 | 0.780 | 0.820 | 0.840 | 0.840 | 0.860 | 0.860 | 0.860 | 0.837 |
| >=30 | 129 | 0.884 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.897 |
| <20 | 78 | 0.603 | 0.718 | 0.756 | 0.808 | 0.833 | 0.846 | 0.846 | 0.773 |
| all | 257 | 0.778 | 0.829 | 0.844 | 0.860 | 0.872 | 0.875 | 0.875 | 0.848 |

AP (all lesions): 0.828

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.603 | 0.756 | 0.808 | 0.833 | 0.833 | 0.846 | 0.846 | 0.789 |
| 20-29 | 50 | 0.780 | 0.840 | 0.840 | 0.860 | 0.860 | 0.860 | 0.860 | 0.843 |
| >=30 | 129 | 0.884 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.897 |
| <20 | 78 | 0.603 | 0.756 | 0.808 | 0.833 | 0.833 | 0.846 | 0.846 | 0.789 |
| all | 257 | 0.778 | 0.844 | 0.860 | 0.872 | 0.872 | 0.875 | 0.875 | 0.854 |

AP (all lesions): 0.833

Patient AUROC: 0.968 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998569

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.933 (125 / 134) |
| Specificity (no-cancer patients not flagged) | 0.917 (33 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.998 (sensitivity + specificity - 1 = 0.879)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.96091 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 210 / 257 |
| False positives (per case) | 28 (0.165) |
| Recall / precision / F1 | 0.817 / 0.882 / 0.848 |
| Recall, lesions < 20 mm (n = 78) | 0.679 |
| Dice: mean over cases with targets / pooled voxels | 0.745 / 0.825 |
| Dice: mean over found lesions | 0.769 |

Best-F1 threshold on this set: 0.976 (F1 0.849). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.773 | 0.667–0.875 |
| sens_lt20_at_0.5fp | 0.756 | 0.623–0.877 |
| sens_lt20_at_1fp | 0.808 | 0.716–0.894 |
| sens_lt20_at_2fp | 0.833 | 0.740–0.917 |
| froc_mean_all | 0.848 | 0.789–0.907 |
| ap_all | 0.828 | 0.769–0.887 |
| patient_auroc | 0.968 | 0.925–0.997 |
| patient_sensitivity | 0.933 | 0.889–0.970 |
| patient_specificity | 0.917 | 0.818–1.000 |
| recall_at_thr | 0.817 | 0.753–0.885 |
| precision_at_thr | 0.882 | 0.838–0.924 |
| f1_at_thr | 0.848 | 0.803–0.891 |
| dice_case_mean | 0.745 | 0.708–0.782 |
