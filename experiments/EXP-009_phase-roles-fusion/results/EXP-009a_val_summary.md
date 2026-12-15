# Scorer results

Scorer 1.3 (2026-12-14) · cases 85 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 285, TP 96, neutral 29, unverifiable 403

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.731 | 0.808 | 0.808 | 0.846 | 0.846 | 0.846 | 0.846 | 0.819 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 63 | 0.889 | 0.905 | 0.905 | 0.905 | 0.905 | 0.905 | 0.905 | 0.902 |
| <20 | 26 | 0.731 | 0.808 | 0.808 | 0.846 | 0.846 | 0.846 | 0.846 | 0.819 |
| all | 109 | 0.835 | 0.872 | 0.872 | 0.881 | 0.881 | 0.881 | 0.881 | 0.872 |

AP (all lesions): 0.856

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.769 | 0.808 | 0.846 | 0.846 | 0.846 | 0.846 | 0.846 | 0.830 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 63 | 0.889 | 0.905 | 0.905 | 0.905 | 0.905 | 0.905 | 0.905 | 0.902 |
| <20 | 26 | 0.769 | 0.808 | 0.846 | 0.846 | 0.846 | 0.846 | 0.846 | 0.830 |
| all | 109 | 0.844 | 0.872 | 0.881 | 0.881 | 0.881 | 0.881 | 0.881 | 0.874 |

AP (all lesions): 0.858

Patient AUROC: 0.994 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998569

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.947 (18 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.999 (sensitivity + specificity - 1 = 0.924)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 0.947)

## Operating point: candidates with score >= 0.96091 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 95 / 109 |
| False positives (per case) | 13 (0.153) |
| Recall / precision / F1 | 0.872 / 0.880 / 0.876 |
| Recall, lesions < 20 mm (n = 26) | 0.808 |
| Dice: mean over cases with targets / pooled voxels | 0.778 / 0.857 |
| Dice: mean over found lesions | 0.782 |

Best-F1 threshold on this set: 0.961 (F1 0.876). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.819 | 0.673–0.952 |
| sens_lt20_at_0.5fp | 0.808 | 0.654–0.960 |
| sens_lt20_at_1fp | 0.846 | 0.700–0.962 |
| sens_lt20_at_2fp | 0.846 | 0.700–0.962 |
| froc_mean_all | 0.872 | 0.810–0.933 |
| ap_all | 0.856 | 0.785–0.924 |
| patient_auroc | 0.994 | 0.981–1.000 |
| patient_sensitivity | 0.955 | 0.902–1.000 |
| patient_specificity | 0.947 | 0.824–1.000 |
| recall_at_thr | 0.872 | 0.808–0.932 |
| precision_at_thr | 0.880 | 0.823–0.933 |
| f1_at_thr | 0.876 | 0.832–0.922 |
| dice_case_mean | 0.778 | 0.733–0.818 |
