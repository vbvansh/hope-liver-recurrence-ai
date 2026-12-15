# Scorer results

Scorer 1.2 (2026-11-30) · cases 170 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 505, FP_duplicate 2, TP 261, neutral 36, unverifiable 327

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.552 | 0.690 | 0.736 | 0.770 | 0.782 | 0.793 | 0.793 | 0.731 |
| 20-29 | 55 | 0.782 | 0.873 | 0.927 | 0.927 | 0.945 | 0.945 | 0.945 | 0.906 |
| >=30 | 154 | 0.896 | 0.909 | 0.909 | 0.909 | 0.909 | 0.909 | 0.909 | 0.907 |
| <20 | 87 | 0.552 | 0.690 | 0.736 | 0.770 | 0.782 | 0.793 | 0.793 | 0.731 |
| all | 296 | 0.774 | 0.838 | 0.861 | 0.872 | 0.878 | 0.882 | 0.882 | 0.855 |

AP (all lesions): 0.845

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.552 | 0.724 | 0.770 | 0.782 | 0.793 | 0.793 | 0.793 | 0.744 |
| 20-29 | 55 | 0.782 | 0.927 | 0.927 | 0.945 | 0.945 | 0.945 | 0.945 | 0.917 |
| >=30 | 154 | 0.896 | 0.909 | 0.909 | 0.909 | 0.909 | 0.909 | 0.909 | 0.907 |
| <20 | 87 | 0.552 | 0.724 | 0.770 | 0.782 | 0.793 | 0.793 | 0.793 | 0.744 |
| all | 296 | 0.774 | 0.858 | 0.872 | 0.878 | 0.882 | 0.882 | 0.882 | 0.861 |

AP (all lesions): 0.851

Patient AUROC: 0.980 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999355

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.910 (122 / 134) |
| Specificity (no-cancer patients not flagged) | 0.917 (33 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.997 (sensitivity + specificity - 1 = 0.887)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.98639 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 242 / 296 |
| False positives (per case) | 32 (0.188) |
| Recall / precision / F1 | 0.818 / 0.883 / 0.849 |
| Recall, lesions < 20 mm (n = 87) | 0.655 |
| Dice: mean over cases with targets / pooled voxels | 0.768 / 0.844 |
| Dice: mean over found lesions | 0.782 |

Best-F1 threshold on this set: 0.983 (F1 0.852). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.731 | 0.610–0.841 |
| sens_lt20_at_0.5fp | 0.736 | 0.598–0.861 |
| sens_lt20_at_1fp | 0.770 | 0.675–0.862 |
| sens_lt20_at_2fp | 0.782 | 0.691–0.869 |
| froc_mean_all | 0.855 | 0.786–0.911 |
| ap_all | 0.845 | 0.783–0.901 |
| patient_auroc | 0.980 | 0.955–0.998 |
| patient_sensitivity | 0.910 | 0.861–0.956 |
| patient_specificity | 0.917 | 0.818–1.000 |
| recall_at_thr | 0.818 | 0.746–0.891 |
| precision_at_thr | 0.883 | 0.840–0.924 |
| f1_at_thr | 0.849 | 0.801–0.893 |
| dice_case_mean | 0.768 | 0.740–0.798 |
