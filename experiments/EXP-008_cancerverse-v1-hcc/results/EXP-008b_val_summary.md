# Scorer results

Scorer 1.2 (2026-11-30) · cases 85 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 496, TP 114, neutral 11, unverifiable 751

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.367 | 0.467 | 0.600 | 0.767 | 0.767 | 0.800 | 0.800 | 0.652 |
| 20-29 | 20 | 0.500 | 0.750 | 0.800 | 0.950 | 0.950 | 0.950 | 0.950 | 0.836 |
| >=30 | 77 | 0.429 | 0.727 | 0.896 | 0.922 | 0.922 | 0.922 | 0.922 | 0.820 |
| <20 | 30 | 0.367 | 0.467 | 0.600 | 0.767 | 0.767 | 0.800 | 0.800 | 0.652 |
| all | 127 | 0.425 | 0.669 | 0.811 | 0.890 | 0.890 | 0.898 | 0.898 | 0.783 |

AP (all lesions): 0.757

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.367 | 0.467 | 0.600 | 0.767 | 0.800 | 0.800 | 0.800 | 0.657 |
| 20-29 | 20 | 0.500 | 0.750 | 0.800 | 0.950 | 0.950 | 0.950 | 0.950 | 0.836 |
| >=30 | 77 | 0.429 | 0.727 | 0.896 | 0.922 | 0.922 | 0.922 | 0.922 | 0.820 |
| <20 | 30 | 0.367 | 0.467 | 0.600 | 0.767 | 0.800 | 0.800 | 0.800 | 0.657 |
| all | 127 | 0.425 | 0.669 | 0.811 | 0.890 | 0.898 | 0.898 | 0.898 | 0.784 |

AP (all lesions): 0.760

Patient AUROC: 0.923 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.993561

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.842 (16 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.992 (sensitivity + specificity - 1 = 0.812)
- best specificity while flagging >= 0.95 of cancer patients: 0.994 (sensitivity 0.955, specificity 0.842)

## Operating point: candidates with score >= 0.992551 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 102 / 127 |
| False positives (per case) | 30 (0.353) |
| Recall / precision / F1 | 0.803 / 0.773 / 0.788 |
| Recall, lesions < 20 mm (n = 30) | 0.567 |
| Dice: mean over cases with targets / pooled voxels | 0.759 / 0.887 |
| Dice: mean over found lesions | 0.787 |

Best-F1 threshold on this set: 0.993 (F1 0.788). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.652 | 0.525–0.782 |
| sens_lt20_at_0.5fp | 0.600 | 0.407–0.769 |
| sens_lt20_at_1fp | 0.767 | 0.576–0.897 |
| sens_lt20_at_2fp | 0.767 | 0.654–0.913 |
| froc_mean_all | 0.783 | 0.697–0.869 |
| ap_all | 0.757 | 0.662–0.846 |
| patient_auroc | 0.923 | 0.821–0.995 |
| patient_sensitivity | 0.955 | 0.901–1.000 |
| patient_specificity | 0.842 | 0.650–1.000 |
| recall_at_thr | 0.803 | 0.735–0.877 |
| precision_at_thr | 0.773 | 0.689–0.861 |
| f1_at_thr | 0.788 | 0.723–0.847 |
| dice_case_mean | 0.759 | 0.711–0.800 |
