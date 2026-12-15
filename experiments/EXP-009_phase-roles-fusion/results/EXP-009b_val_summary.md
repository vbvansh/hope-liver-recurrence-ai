# Scorer results

Scorer 1.3 (2026-12-14) · cases 85 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 282, FP_duplicate 1, TP 97, neutral 30, unverifiable 289

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.731 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.764 |
| 20-29 | 20 | 0.800 | 0.850 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.879 |
| >=30 | 63 | 0.889 | 0.937 | 0.937 | 0.937 | 0.937 | 0.937 | 0.937 | 0.930 |
| <20 | 26 | 0.731 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.764 |
| all | 109 | 0.835 | 0.881 | 0.890 | 0.890 | 0.890 | 0.890 | 0.890 | 0.881 |

AP (all lesions): 0.869

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.731 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.764 |
| 20-29 | 20 | 0.800 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.886 |
| >=30 | 63 | 0.921 | 0.937 | 0.937 | 0.937 | 0.937 | 0.937 | 0.937 | 0.934 |
| <20 | 26 | 0.731 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.764 |
| all | 109 | 0.853 | 0.890 | 0.890 | 0.890 | 0.890 | 0.890 | 0.890 | 0.885 |

AP (all lesions): 0.870

Patient AUROC: 0.998 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999355

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 1.000 (19 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.999 (sensitivity + specificity - 1 = 0.970)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 1.000)

## Operating point: candidates with score >= 0.989982 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 93 / 109 |
| False positives (per case) | 11 (0.129) |
| Recall / precision / F1 | 0.853 / 0.894 / 0.873 |
| Recall, lesions < 20 mm (n = 26) | 0.731 |
| Dice: mean over cases with targets / pooled voxels | 0.770 / 0.831 |
| Dice: mean over found lesions | 0.767 |

Best-F1 threshold on this set: 0.990 (F1 0.873). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.764 | 0.575–0.952 |
| sens_lt20_at_0.5fp | 0.769 | 0.600–0.955 |
| sens_lt20_at_1fp | 0.769 | 0.600–0.955 |
| sens_lt20_at_2fp | 0.769 | 0.600–0.955 |
| froc_mean_all | 0.881 | 0.810–0.951 |
| ap_all | 0.869 | 0.800–0.945 |
| patient_auroc | 0.998 | 0.993–1.000 |
| patient_sensitivity | 0.955 | 0.903–1.000 |
| patient_specificity | 1.000 | 1.000–1.000 |
| recall_at_thr | 0.853 | 0.777–0.932 |
| precision_at_thr | 0.894 | 0.840–0.945 |
| f1_at_thr | 0.873 | 0.817–0.927 |
| dice_case_mean | 0.770 | 0.734–0.804 |
