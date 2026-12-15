# Scorer results

Scorer 1.3 (2026-12-14) · cases 85 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 496, TP 97, neutral 29, unverifiable 750

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.423 | 0.538 | 0.654 | 0.769 | 0.769 | 0.769 | 0.769 | 0.670 |
| 20-29 | 20 | 0.500 | 0.750 | 0.800 | 0.950 | 0.950 | 0.950 | 0.950 | 0.836 |
| >=30 | 63 | 0.333 | 0.683 | 0.889 | 0.921 | 0.921 | 0.921 | 0.921 | 0.798 |
| <20 | 26 | 0.423 | 0.538 | 0.654 | 0.769 | 0.769 | 0.769 | 0.769 | 0.670 |
| all | 109 | 0.385 | 0.661 | 0.817 | 0.890 | 0.890 | 0.890 | 0.890 | 0.775 |

AP (all lesions): 0.700

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.423 | 0.538 | 0.654 | 0.769 | 0.769 | 0.769 | 0.769 | 0.670 |
| 20-29 | 20 | 0.500 | 0.750 | 0.800 | 0.950 | 0.950 | 0.950 | 0.950 | 0.836 |
| >=30 | 63 | 0.333 | 0.683 | 0.889 | 0.921 | 0.921 | 0.921 | 0.921 | 0.798 |
| <20 | 26 | 0.423 | 0.538 | 0.654 | 0.769 | 0.769 | 0.769 | 0.769 | 0.670 |
| all | 109 | 0.385 | 0.661 | 0.817 | 0.890 | 0.890 | 0.890 | 0.890 | 0.775 |

AP (all lesions): 0.702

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
| Lesions found / all | 89 / 109 |
| False positives (per case) | 30 (0.353) |
| Recall / precision / F1 | 0.817 / 0.748 / 0.781 |
| Recall, lesions < 20 mm (n = 26) | 0.654 |
| Dice: mean over cases with targets / pooled voxels | 0.738 / 0.832 |
| Dice: mean over found lesions | 0.773 |

Best-F1 threshold on this set: 0.993 (F1 0.781). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.670 | 0.534–0.820 |
| sens_lt20_at_0.5fp | 0.654 | 0.500–0.824 |
| sens_lt20_at_1fp | 0.769 | 0.567–0.917 |
| sens_lt20_at_2fp | 0.769 | 0.636–0.917 |
| froc_mean_all | 0.775 | 0.680–0.873 |
| ap_all | 0.700 | 0.596–0.818 |
| patient_auroc | 0.923 | 0.821–0.995 |
| patient_sensitivity | 0.955 | 0.901–1.000 |
| patient_specificity | 0.842 | 0.650–1.000 |
| recall_at_thr | 0.817 | 0.744–0.893 |
| precision_at_thr | 0.748 | 0.652–0.844 |
| f1_at_thr | 0.781 | 0.710–0.848 |
| dice_case_mean | 0.738 | 0.688–0.784 |
