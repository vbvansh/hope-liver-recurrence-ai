# Scorer results

Scorer 1.3 (2026-12-14) · cases 113 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 1845, FP_duplicate 1, TP 184, neutral 1

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 191 | 0.000 | 0.016 | 0.031 | 0.063 | 0.073 | 0.099 | 0.120 | 0.058 |
| 10-19 | 141 | 0.106 | 0.170 | 0.241 | 0.255 | 0.312 | 0.362 | 0.376 | 0.260 |
| 20-29 | 70 | 0.457 | 0.557 | 0.600 | 0.600 | 0.614 | 0.629 | 0.629 | 0.584 |
| >=30 | 84 | 0.702 | 0.714 | 0.726 | 0.726 | 0.726 | 0.726 | 0.726 | 0.721 |
| <20 | 332 | 0.045 | 0.081 | 0.120 | 0.145 | 0.175 | 0.211 | 0.229 | 0.144 |
| all | 486 | 0.218 | 0.259 | 0.294 | 0.311 | 0.333 | 0.360 | 0.372 | 0.307 |

AP (all lesions): 0.309

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 191 | 0.000 | 0.016 | 0.031 | 0.063 | 0.073 | 0.099 | 0.120 | 0.058 |
| 10-19 | 141 | 0.106 | 0.170 | 0.241 | 0.255 | 0.312 | 0.362 | 0.376 | 0.260 |
| 20-29 | 70 | 0.457 | 0.557 | 0.600 | 0.600 | 0.614 | 0.629 | 0.629 | 0.584 |
| >=30 | 84 | 0.702 | 0.714 | 0.726 | 0.726 | 0.726 | 0.726 | 0.726 | 0.721 |
| <20 | 332 | 0.045 | 0.081 | 0.120 | 0.145 | 0.175 | 0.211 | 0.229 | 0.144 |
| all | 486 | 0.218 | 0.259 | 0.294 | 0.311 | 0.333 | 0.360 | 0.372 | 0.307 |

AP (all lesions): 0.309

Patient AUROC: — (one class only) (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.995672

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.788 (89 / 113) |
| Specificity (no-cancer patients not flagged) | — (0 / 0) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: — (sensitivity + specificity - 1 = —)
- best specificity while flagging >= 0.95 of cancer patients: —

## Operating point: candidates with score >= 0.996715 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 103 / 486 |
| False positives (per case) | 7 (0.062) |
| Recall / precision / F1 | 0.212 / 0.936 / 0.346 |
| Recall, lesions < 20 mm (n = 332) | 0.042 |
| Dice: mean over cases with targets / pooled voxels | 0.600 / 0.734 |
| Dice: mean over found lesions | 0.797 |

Best-F1 threshold on this set: 0.798 (F1 0.421). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.144 | 0.099–0.208 |
| sens_lt20_at_0.5fp | 0.120 | 0.079–0.180 |
| sens_lt20_at_1fp | 0.145 | 0.092–0.203 |
| sens_lt20_at_2fp | 0.175 | 0.119–0.251 |
| froc_mean_all | 0.307 | 0.235–0.403 |
| ap_all | 0.309 | 0.238–0.405 |
| patient_auroc | — | — |
| patient_sensitivity | 0.788 | 0.717–0.858 |
| patient_specificity | — | — |
| recall_at_thr | 0.212 | 0.157–0.295 |
| precision_at_thr | 0.936 | 0.887–0.980 |
| f1_at_thr | 0.346 | 0.267–0.451 |
| dice_case_mean | 0.600 | 0.536–0.665 |
