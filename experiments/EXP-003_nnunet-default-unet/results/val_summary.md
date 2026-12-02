# Scorer results

Scorer 1.2 (2026-11-30) · cases 85 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 310, TP 113, neutral 11, unverifiable 508

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.600 | 0.633 | 0.700 | 0.700 | 0.700 | 0.800 | 0.800 | 0.705 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 77 | 0.896 | 0.922 | 0.922 | 0.922 | 0.935 | 0.935 | 0.935 | 0.924 |
| <20 | 30 | 0.600 | 0.633 | 0.700 | 0.700 | 0.700 | 0.800 | 0.800 | 0.705 |
| all | 127 | 0.811 | 0.843 | 0.858 | 0.858 | 0.866 | 0.890 | 0.890 | 0.859 |

AP (all lesions): 0.858

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.600 | 0.667 | 0.700 | 0.733 | 0.800 | 0.800 | 0.800 | 0.729 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 77 | 0.896 | 0.922 | 0.922 | 0.935 | 0.935 | 0.935 | 0.935 | 0.926 |
| <20 | 30 | 0.600 | 0.667 | 0.700 | 0.733 | 0.800 | 0.800 | 0.800 | 0.729 |
| all | 127 | 0.811 | 0.850 | 0.858 | 0.874 | 0.890 | 0.890 | 0.890 | 0.866 |

AP (all lesions): 0.864

Patient AUROC: 0.990 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.997516

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.947 (18 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.997 (sensitivity + specificity - 1 = 0.932)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.947)

## Operating point: candidates with score >= 0.992573 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 102 / 127 |
| False positives (per case) | 7 (0.082) |
| Recall / precision / F1 | 0.803 / 0.936 / 0.864 |
| Recall, lesions < 20 mm (n = 30) | 0.567 |
| Dice: mean over cases with targets / pooled voxels | 0.776 / 0.890 |
| Dice: mean over found lesions | 0.777 |

Best-F1 threshold on this set: 0.993 (F1 0.864). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.705 | 0.543–0.871 |
| sens_lt20_at_0.5fp | 0.700 | 0.525–0.889 |
| sens_lt20_at_1fp | 0.700 | 0.531–0.889 |
| sens_lt20_at_2fp | 0.700 | 0.543–0.914 |
| froc_mean_all | 0.859 | 0.791–0.928 |
| ap_all | 0.858 | 0.790–0.927 |
| patient_auroc | 0.990 | 0.969–1.000 |
| patient_sensitivity | 0.955 | 0.898–1.000 |
| patient_specificity | 0.947 | 0.824–1.000 |
| recall_at_thr | 0.803 | 0.734–0.881 |
| precision_at_thr | 0.936 | 0.892–0.979 |
| f1_at_thr | 0.864 | 0.820–0.913 |
| dice_case_mean | 0.776 | 0.737–0.811 |
