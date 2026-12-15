# Scorer results

Scorer 1.3 (2026-12-14) · cases 85 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 282, FP_duplicate 1, TP 97, neutral 30, unverifiable 289

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.692 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.758 |
| 20-29 | 20 | 0.800 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.886 |
| >=30 | 63 | 0.889 | 0.921 | 0.937 | 0.937 | 0.937 | 0.937 | 0.937 | 0.927 |
| <20 | 26 | 0.692 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.758 |
| all | 109 | 0.826 | 0.881 | 0.890 | 0.890 | 0.890 | 0.890 | 0.890 | 0.879 |

AP (all lesions): 0.867

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.731 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.764 |
| 20-29 | 20 | 0.800 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.886 |
| >=30 | 63 | 0.905 | 0.937 | 0.937 | 0.937 | 0.937 | 0.937 | 0.937 | 0.932 |
| <20 | 26 | 0.731 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.769 | 0.764 |
| all | 109 | 0.844 | 0.890 | 0.890 | 0.890 | 0.890 | 0.890 | 0.890 | 0.883 |

AP (all lesions): 0.868

Patient AUROC: 0.994 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998569

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.947 (18 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.999 (sensitivity + specificity - 1 = 0.924)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 0.947)

## Operating point: candidates with score >= 0.993361 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 92 / 109 |
| False positives (per case) | 11 (0.129) |
| Recall / precision / F1 | 0.844 / 0.893 / 0.868 |
| Recall, lesions < 20 mm (n = 26) | 0.731 |
| Dice: mean over cases with targets / pooled voxels | 0.762 / 0.825 |
| Dice: mean over found lesions | 0.770 |

Best-F1 threshold on this set: 0.993 (F1 0.868). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.758 | 0.579–0.950 |
| sens_lt20_at_0.5fp | 0.769 | 0.600–0.955 |
| sens_lt20_at_1fp | 0.769 | 0.600–0.955 |
| sens_lt20_at_2fp | 0.769 | 0.600–0.955 |
| froc_mean_all | 0.879 | 0.810–0.951 |
| ap_all | 0.867 | 0.797–0.944 |
| patient_auroc | 0.994 | 0.981–1.000 |
| patient_sensitivity | 0.955 | 0.902–1.000 |
| patient_specificity | 0.947 | 0.824–1.000 |
| recall_at_thr | 0.844 | 0.763–0.932 |
| precision_at_thr | 0.893 | 0.837–0.949 |
| f1_at_thr | 0.868 | 0.808–0.929 |
| dice_case_mean | 0.762 | 0.721–0.802 |
