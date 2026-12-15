# Scorer results

Scorer 1.2 (2026-11-30) · cases 170 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 1327, FP_duplicate 1, TP 259, neutral 40, unverifiable 1139

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.414 | 0.563 | 0.701 | 0.747 | 0.759 | 0.805 | 0.805 | 0.685 |
| 20-29 | 55 | 0.673 | 0.727 | 0.818 | 0.836 | 0.836 | 0.855 | 0.855 | 0.800 |
| >=30 | 154 | 0.552 | 0.883 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.864 |
| <20 | 87 | 0.414 | 0.563 | 0.701 | 0.747 | 0.759 | 0.805 | 0.805 | 0.685 |
| all | 296 | 0.534 | 0.760 | 0.838 | 0.855 | 0.858 | 0.875 | 0.875 | 0.799 |

AP (all lesions): 0.777

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.414 | 0.586 | 0.736 | 0.747 | 0.770 | 0.805 | 0.805 | 0.695 |
| 20-29 | 55 | 0.673 | 0.764 | 0.836 | 0.836 | 0.836 | 0.855 | 0.855 | 0.808 |
| >=30 | 154 | 0.552 | 0.890 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.865 |
| <20 | 87 | 0.414 | 0.586 | 0.736 | 0.747 | 0.770 | 0.805 | 0.805 | 0.695 |
| all | 296 | 0.534 | 0.777 | 0.851 | 0.855 | 0.861 | 0.875 | 0.875 | 0.804 |

AP (all lesions): 0.779

Patient AUROC: 0.906 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.993561

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.940 (126 / 134) |
| Specificity (no-cancer patients not flagged) | 0.806 (29 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.993 (sensitivity + specificity - 1 = 0.753)
- best specificity while flagging >= 0.95 of cancer patients: 0.991 (sensitivity 0.955, specificity 0.778)

## Operating point: candidates with score >= 0.992551 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 237 / 296 |
| False positives (per case) | 52 (0.306) |
| Recall / precision / F1 | 0.801 / 0.820 / 0.810 |
| Recall, lesions < 20 mm (n = 87) | 0.609 |
| Dice: mean over cases with targets / pooled voxels | 0.757 / 0.841 |
| Dice: mean over found lesions | 0.779 |

Best-F1 threshold on this set: 0.994 (F1 0.817). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.685 | 0.589–0.768 |
| sens_lt20_at_0.5fp | 0.701 | 0.554–0.808 |
| sens_lt20_at_1fp | 0.747 | 0.654–0.824 |
| sens_lt20_at_2fp | 0.759 | 0.686–0.830 |
| froc_mean_all | 0.799 | 0.736–0.861 |
| ap_all | 0.777 | 0.721–0.835 |
| patient_auroc | 0.906 | 0.830–0.968 |
| patient_sensitivity | 0.940 | 0.896–0.977 |
| patient_specificity | 0.806 | 0.675–0.926 |
| recall_at_thr | 0.801 | 0.733–0.867 |
| precision_at_thr | 0.820 | 0.762–0.873 |
| f1_at_thr | 0.810 | 0.764–0.854 |
| dice_case_mean | 0.757 | 0.720–0.790 |
