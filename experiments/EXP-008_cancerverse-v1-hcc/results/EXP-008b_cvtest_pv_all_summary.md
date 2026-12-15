# Scorer results

Scorer 1.3 (2026-12-14) · cases 113 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 1656, TP 370, neutral 51

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 191 | 0.136 | 0.288 | 0.393 | 0.508 | 0.586 | 0.623 | 0.623 | 0.451 |
| 10-19 | 141 | 0.340 | 0.496 | 0.638 | 0.738 | 0.766 | 0.773 | 0.780 | 0.647 |
| 20-29 | 70 | 0.586 | 0.686 | 0.800 | 0.886 | 0.886 | 0.886 | 0.886 | 0.802 |
| >=30 | 84 | 0.429 | 0.690 | 0.893 | 0.917 | 0.929 | 0.929 | 0.929 | 0.816 |
| <20 | 332 | 0.223 | 0.377 | 0.497 | 0.605 | 0.663 | 0.687 | 0.690 | 0.534 |
| all | 486 | 0.311 | 0.475 | 0.609 | 0.700 | 0.741 | 0.757 | 0.759 | 0.622 |

AP (all lesions): 0.672

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 191 | 0.136 | 0.288 | 0.393 | 0.508 | 0.586 | 0.623 | 0.623 | 0.451 |
| 10-19 | 141 | 0.340 | 0.496 | 0.638 | 0.738 | 0.766 | 0.773 | 0.780 | 0.647 |
| 20-29 | 70 | 0.586 | 0.686 | 0.800 | 0.886 | 0.886 | 0.886 | 0.886 | 0.802 |
| >=30 | 84 | 0.429 | 0.690 | 0.893 | 0.917 | 0.929 | 0.929 | 0.929 | 0.816 |
| <20 | 332 | 0.223 | 0.377 | 0.497 | 0.605 | 0.663 | 0.687 | 0.690 | 0.534 |
| all | 486 | 0.311 | 0.475 | 0.609 | 0.700 | 0.741 | 0.757 | 0.759 | 0.622 |

AP (all lesions): 0.672

Patient AUROC: — (one class only) (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.993561

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.947 (107 / 113) |
| Specificity (no-cancer patients not flagged) | — (0 / 0) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: — (sensitivity + specificity - 1 = —)
- best specificity while flagging >= 0.95 of cancer patients: —

## Operating point: candidates with score >= 0.992551 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 293 / 486 |
| False positives (per case) | 55 (0.487) |
| Recall / precision / F1 | 0.603 / 0.842 / 0.703 |
| Recall, lesions < 20 mm (n = 332) | 0.488 |
| Dice: mean over cases with targets / pooled voxels | 0.764 / 0.863 |
| Dice: mean over found lesions | 0.825 |

Best-F1 threshold on this set: 0.951 (F1 0.731). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.534 | 0.452–0.635 |
| sens_lt20_at_0.5fp | 0.497 | 0.384–0.622 |
| sens_lt20_at_1fp | 0.605 | 0.500–0.719 |
| sens_lt20_at_2fp | 0.663 | 0.578–0.753 |
| froc_mean_all | 0.622 | 0.546–0.710 |
| ap_all | 0.672 | 0.599–0.750 |
| patient_auroc | — | — |
| patient_sensitivity | 0.947 | 0.903–0.982 |
| patient_specificity | — | — |
| recall_at_thr | 0.603 | 0.525–0.692 |
| precision_at_thr | 0.842 | 0.783–0.892 |
| f1_at_thr | 0.703 | 0.644–0.762 |
| dice_case_mean | 0.764 | 0.712–0.811 |
