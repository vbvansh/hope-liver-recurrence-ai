# Scorer results

Scorer 1.2 (2026-11-30) · cases 170 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 568, FP_duplicate 1, TP 261, neutral 41, unverifiable 360

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.586 | 0.701 | 0.736 | 0.793 | 0.805 | 0.816 | 0.816 | 0.750 |
| 20-29 | 55 | 0.800 | 0.891 | 0.909 | 0.927 | 0.927 | 0.927 | 0.927 | 0.901 |
| >=30 | 154 | 0.870 | 0.896 | 0.896 | 0.903 | 0.903 | 0.903 | 0.903 | 0.896 |
| <20 | 87 | 0.586 | 0.701 | 0.736 | 0.793 | 0.805 | 0.816 | 0.816 | 0.750 |
| all | 296 | 0.774 | 0.838 | 0.851 | 0.875 | 0.878 | 0.882 | 0.882 | 0.854 |

AP (all lesions): 0.849

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.621 | 0.724 | 0.793 | 0.805 | 0.816 | 0.816 | 0.816 | 0.770 |
| 20-29 | 55 | 0.818 | 0.909 | 0.927 | 0.927 | 0.927 | 0.927 | 0.927 | 0.909 |
| >=30 | 154 | 0.883 | 0.896 | 0.903 | 0.903 | 0.903 | 0.903 | 0.903 | 0.899 |
| <20 | 87 | 0.621 | 0.724 | 0.793 | 0.805 | 0.816 | 0.816 | 0.816 | 0.770 |
| all | 296 | 0.794 | 0.848 | 0.875 | 0.878 | 0.882 | 0.882 | 0.882 | 0.863 |

AP (all lesions): 0.856

Patient AUROC: 0.980 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999355

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.910 (122 / 134) |
| Specificity (no-cancer patients not flagged) | 0.917 (33 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.997 (sensitivity + specificity - 1 = 0.887)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.989982 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 234 / 296 |
| False positives (per case) | 24 (0.141) |
| Recall / precision / F1 | 0.791 / 0.907 / 0.845 |
| Recall, lesions < 20 mm (n = 87) | 0.609 |
| Dice: mean over cases with targets / pooled voxels | 0.772 / 0.842 |
| Dice: mean over found lesions | 0.786 |

Best-F1 threshold on this set: 0.942 (F1 0.858). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.750 | 0.629–0.859 |
| sens_lt20_at_0.5fp | 0.736 | 0.600–0.862 |
| sens_lt20_at_1fp | 0.793 | 0.667–0.904 |
| sens_lt20_at_2fp | 0.805 | 0.695–0.907 |
| froc_mean_all | 0.854 | 0.792–0.917 |
| ap_all | 0.849 | 0.787–0.909 |
| patient_auroc | 0.980 | 0.955–0.998 |
| patient_sensitivity | 0.910 | 0.861–0.956 |
| patient_specificity | 0.917 | 0.818–1.000 |
| recall_at_thr | 0.791 | 0.713–0.870 |
| precision_at_thr | 0.907 | 0.863–0.947 |
| f1_at_thr | 0.845 | 0.796–0.888 |
| dice_case_mean | 0.772 | 0.744–0.802 |
