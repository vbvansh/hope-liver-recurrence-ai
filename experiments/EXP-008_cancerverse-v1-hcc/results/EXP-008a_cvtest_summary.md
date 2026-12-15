# Scorer results

Scorer 1.3 (2026-12-14) · cases 68 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 1188, FP_duplicate 1, TP 102, neutral 1

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 113 | 0.000 | 0.018 | 0.027 | 0.053 | 0.062 | 0.097 | 0.115 | 0.053 |
| 10-19 | 62 | 0.145 | 0.177 | 0.290 | 0.323 | 0.403 | 0.419 | 0.452 | 0.316 |
| 20-29 | 32 | 0.406 | 0.531 | 0.594 | 0.594 | 0.594 | 0.625 | 0.625 | 0.567 |
| >=30 | 49 | 0.755 | 0.816 | 0.816 | 0.816 | 0.816 | 0.816 | 0.816 | 0.808 |
| <20 | 175 | 0.051 | 0.074 | 0.120 | 0.149 | 0.183 | 0.211 | 0.234 | 0.146 |
| all | 256 | 0.230 | 0.273 | 0.312 | 0.332 | 0.355 | 0.379 | 0.395 | 0.325 |

AP (all lesions): 0.320

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 113 | 0.000 | 0.018 | 0.027 | 0.053 | 0.062 | 0.097 | 0.115 | 0.053 |
| 10-19 | 62 | 0.145 | 0.177 | 0.290 | 0.323 | 0.403 | 0.419 | 0.452 | 0.316 |
| 20-29 | 32 | 0.406 | 0.531 | 0.594 | 0.594 | 0.594 | 0.625 | 0.625 | 0.567 |
| >=30 | 49 | 0.755 | 0.816 | 0.816 | 0.816 | 0.816 | 0.816 | 0.816 | 0.808 |
| <20 | 175 | 0.051 | 0.074 | 0.120 | 0.149 | 0.183 | 0.211 | 0.234 | 0.146 |
| all | 256 | 0.230 | 0.273 | 0.312 | 0.332 | 0.355 | 0.379 | 0.395 | 0.325 |

AP (all lesions): 0.320

Patient AUROC: — (one class only) (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.995672

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.750 (51 / 68) |
| Specificity (no-cancer patients not flagged) | — (0 / 0) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: — (sensitivity + specificity - 1 = —)
- best specificity while flagging >= 0.95 of cancer patients: —

## Operating point: candidates with score >= 0.996715 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 58 / 256 |
| False positives (per case) | 5 (0.074) |
| Recall / precision / F1 | 0.227 / 0.921 / 0.364 |
| Recall, lesions < 20 mm (n = 175) | 0.046 |
| Dice: mean over cases with targets / pooled voxels | 0.595 / 0.732 |
| Dice: mean over found lesions | 0.788 |

Best-F1 threshold on this set: 0.815 (F1 0.438). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.146 | 0.086–0.221 |
| sens_lt20_at_0.5fp | 0.120 | 0.058–0.203 |
| sens_lt20_at_1fp | 0.149 | 0.081–0.231 |
| sens_lt20_at_2fp | 0.183 | 0.101–0.261 |
| froc_mean_all | 0.325 | 0.225–0.449 |
| ap_all | 0.320 | 0.220–0.444 |
| patient_auroc | — | — |
| patient_sensitivity | 0.750 | 0.647–0.853 |
| patient_specificity | — | — |
| recall_at_thr | 0.227 | 0.150–0.335 |
| precision_at_thr | 0.921 | 0.848–0.982 |
| f1_at_thr | 0.364 | 0.257–0.496 |
| dice_case_mean | 0.595 | 0.508–0.671 |
