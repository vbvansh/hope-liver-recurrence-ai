# Scorer results

Scorer 1.2 (2026-11-30) · cases 170 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 588, FP_duplicate 3, TP 263, neutral 34, unverifiable 548

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.609 | 0.736 | 0.770 | 0.816 | 0.839 | 0.851 | 0.851 | 0.782 |
| 20-29 | 55 | 0.782 | 0.836 | 0.855 | 0.855 | 0.873 | 0.873 | 0.873 | 0.849 |
| >=30 | 154 | 0.877 | 0.903 | 0.903 | 0.916 | 0.916 | 0.916 | 0.916 | 0.906 |
| <20 | 87 | 0.609 | 0.736 | 0.770 | 0.816 | 0.839 | 0.851 | 0.851 | 0.782 |
| all | 296 | 0.780 | 0.841 | 0.855 | 0.875 | 0.885 | 0.889 | 0.889 | 0.859 |

AP (all lesions): 0.849

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.609 | 0.770 | 0.816 | 0.839 | 0.839 | 0.851 | 0.851 | 0.796 |
| 20-29 | 55 | 0.782 | 0.855 | 0.855 | 0.873 | 0.873 | 0.873 | 0.873 | 0.855 |
| >=30 | 154 | 0.877 | 0.903 | 0.916 | 0.916 | 0.916 | 0.916 | 0.916 | 0.908 |
| <20 | 87 | 0.609 | 0.770 | 0.816 | 0.839 | 0.839 | 0.851 | 0.851 | 0.796 |
| all | 296 | 0.780 | 0.855 | 0.875 | 0.885 | 0.885 | 0.889 | 0.889 | 0.865 |

AP (all lesions): 0.854

Patient AUROC: 0.968 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998569

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.933 (125 / 134) |
| Specificity (no-cancer patients not flagged) | 0.917 (33 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.998 (sensitivity + specificity - 1 = 0.879)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.960215 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 244 / 296 |
| False positives (per case) | 28 (0.165) |
| Recall / precision / F1 | 0.824 / 0.897 / 0.859 |
| Recall, lesions < 20 mm (n = 87) | 0.701 |
| Dice: mean over cases with targets / pooled voxels | 0.761 / 0.853 |
| Dice: mean over found lesions | 0.778 |

Best-F1 threshold on this set: 0.962 (F1 0.859). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.782 | 0.684–0.871 |
| sens_lt20_at_0.5fp | 0.770 | 0.643–0.883 |
| sens_lt20_at_1fp | 0.816 | 0.732–0.901 |
| sens_lt20_at_2fp | 0.839 | 0.759–0.917 |
| froc_mean_all | 0.859 | 0.805–0.912 |
| ap_all | 0.849 | 0.794–0.900 |
| patient_auroc | 0.968 | 0.925–0.997 |
| patient_sensitivity | 0.933 | 0.889–0.970 |
| patient_specificity | 0.917 | 0.818–1.000 |
| recall_at_thr | 0.824 | 0.763–0.885 |
| precision_at_thr | 0.897 | 0.859–0.933 |
| f1_at_thr | 0.859 | 0.817–0.896 |
| dice_case_mean | 0.761 | 0.726–0.796 |
