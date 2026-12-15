# Scorer results

Scorer 1.3 (2026-12-14) · cases 170 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 356, FP_duplicate 1, TP 214, neutral 76, unverifiable 185

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.577 | 0.615 | 0.628 | 0.628 | 0.654 | 0.654 | 0.654 | 0.630 |
| 20-29 | 50 | 0.800 | 0.860 | 0.860 | 0.860 | 0.860 | 0.860 | 0.860 | 0.851 |
| >=30 | 129 | 0.930 | 0.930 | 0.930 | 0.930 | 0.930 | 0.930 | 0.930 | 0.930 |
| <20 | 78 | 0.577 | 0.615 | 0.628 | 0.628 | 0.654 | 0.654 | 0.654 | 0.630 |
| all | 257 | 0.798 | 0.821 | 0.825 | 0.825 | 0.833 | 0.833 | 0.833 | 0.824 |

AP (all lesions): 0.811

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.615 | 0.628 | 0.628 | 0.641 | 0.654 | 0.654 | 0.654 | 0.639 |
| 20-29 | 50 | 0.820 | 0.860 | 0.860 | 0.860 | 0.860 | 0.860 | 0.860 | 0.854 |
| >=30 | 129 | 0.930 | 0.930 | 0.930 | 0.930 | 0.930 | 0.930 | 0.930 | 0.930 |
| <20 | 78 | 0.615 | 0.628 | 0.628 | 0.641 | 0.654 | 0.654 | 0.654 | 0.639 |
| all | 257 | 0.813 | 0.825 | 0.825 | 0.829 | 0.833 | 0.833 | 0.833 | 0.827 |

AP (all lesions): 0.813

Patient AUROC: 0.991 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998045

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.985 (132 / 134) |
| Specificity (no-cancer patients not flagged) | 0.917 (33 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.916 (sensitivity + specificity - 1 = 0.917)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.990257 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 205 / 257 |
| False positives (per case) | 21 (0.124) |
| Recall / precision / F1 | 0.798 / 0.907 / 0.849 |
| Recall, lesions < 20 mm (n = 78) | 0.577 |
| Dice: mean over cases with targets / pooled voxels | 0.753 / 0.802 |
| Dice: mean over found lesions | 0.764 |

Best-F1 threshold on this set: 0.984 (F1 0.852). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.630 | 0.471–0.784 |
| sens_lt20_at_0.5fp | 0.628 | 0.465–0.787 |
| sens_lt20_at_1fp | 0.628 | 0.465–0.787 |
| sens_lt20_at_2fp | 0.654 | 0.495–0.804 |
| froc_mean_all | 0.824 | 0.761–0.890 |
| ap_all | 0.811 | 0.747–0.882 |
| patient_auroc | 0.991 | 0.979–1.000 |
| patient_sensitivity | 0.985 | 0.962–1.000 |
| patient_specificity | 0.917 | 0.821–1.000 |
| recall_at_thr | 0.798 | 0.738–0.867 |
| precision_at_thr | 0.907 | 0.848–0.960 |
| f1_at_thr | 0.849 | 0.800–0.898 |
| dice_case_mean | 0.753 | 0.721–0.783 |
