# Scorer results

Scorer 1.2 (2026-11-30) · cases 170 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 357, FP_duplicate 1, TP 249, neutral 33, unverifiable 192

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.586 | 0.621 | 0.644 | 0.644 | 0.667 | 0.667 | 0.667 | 0.642 |
| 20-29 | 55 | 0.800 | 0.873 | 0.873 | 0.873 | 0.873 | 0.873 | 0.873 | 0.862 |
| >=30 | 154 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 |
| <20 | 87 | 0.586 | 0.621 | 0.644 | 0.644 | 0.667 | 0.667 | 0.667 | 0.642 |
| all | 296 | 0.804 | 0.828 | 0.834 | 0.834 | 0.841 | 0.841 | 0.841 | 0.832 |

AP (all lesions): 0.821

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.621 | 0.644 | 0.644 | 0.655 | 0.667 | 0.667 | 0.667 | 0.652 |
| 20-29 | 55 | 0.818 | 0.873 | 0.873 | 0.873 | 0.873 | 0.873 | 0.873 | 0.865 |
| >=30 | 154 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 |
| <20 | 87 | 0.621 | 0.644 | 0.644 | 0.655 | 0.667 | 0.667 | 0.667 | 0.652 |
| all | 296 | 0.818 | 0.834 | 0.834 | 0.838 | 0.841 | 0.841 | 0.841 | 0.835 |

AP (all lesions): 0.823

Patient AUROC: 0.991 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998045

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.985 (132 / 134) |
| Specificity (no-cancer patients not flagged) | 0.917 (33 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.916 (sensitivity + specificity - 1 = 0.917)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.967246 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 241 / 296 |
| False positives (per case) | 26 (0.153) |
| Recall / precision / F1 | 0.814 / 0.903 / 0.856 |
| Recall, lesions < 20 mm (n = 87) | 0.609 |
| Dice: mean over cases with targets / pooled voxels | 0.767 / 0.836 |
| Dice: mean over found lesions | 0.774 |

Best-F1 threshold on this set: 0.984 (F1 0.860). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.642 | 0.501–0.779 |
| sens_lt20_at_0.5fp | 0.644 | 0.494–0.785 |
| sens_lt20_at_1fp | 0.644 | 0.494–0.786 |
| sens_lt20_at_2fp | 0.667 | 0.520–0.798 |
| froc_mean_all | 0.832 | 0.773–0.891 |
| ap_all | 0.821 | 0.763–0.883 |
| patient_auroc | 0.991 | 0.979–1.000 |
| patient_sensitivity | 0.985 | 0.962–1.000 |
| patient_specificity | 0.917 | 0.821–1.000 |
| recall_at_thr | 0.814 | 0.758–0.875 |
| precision_at_thr | 0.903 | 0.850–0.951 |
| f1_at_thr | 0.856 | 0.811–0.901 |
| dice_case_mean | 0.767 | 0.737–0.798 |
