# Scorer results

Scorer 1.3 (2026-12-14) · cases 170 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 616, FP_duplicate 2, TP 214, neutral 71, unverifiable 657

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.462 | 0.603 | 0.628 | 0.641 | 0.654 | 0.705 | 0.718 | 0.630 |
| 20-29 | 50 | 0.760 | 0.820 | 0.820 | 0.820 | 0.820 | 0.820 | 0.820 | 0.811 |
| >=30 | 129 | 0.891 | 0.907 | 0.907 | 0.907 | 0.907 | 0.907 | 0.907 | 0.905 |
| <20 | 78 | 0.462 | 0.603 | 0.628 | 0.641 | 0.654 | 0.705 | 0.718 | 0.630 |
| all | 257 | 0.735 | 0.798 | 0.805 | 0.809 | 0.813 | 0.829 | 0.833 | 0.803 |

AP (all lesions): 0.782

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.462 | 0.615 | 0.641 | 0.654 | 0.705 | 0.718 | 0.718 | 0.645 |
| 20-29 | 50 | 0.760 | 0.820 | 0.820 | 0.820 | 0.820 | 0.820 | 0.820 | 0.811 |
| >=30 | 129 | 0.891 | 0.907 | 0.907 | 0.907 | 0.907 | 0.907 | 0.907 | 0.905 |
| <20 | 78 | 0.462 | 0.615 | 0.641 | 0.654 | 0.705 | 0.718 | 0.718 | 0.645 |
| all | 257 | 0.735 | 0.802 | 0.809 | 0.813 | 0.829 | 0.833 | 0.833 | 0.808 |

AP (all lesions): 0.787

Patient AUROC: 0.962 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.997516

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.985 (132 / 134) |
| Specificity (no-cancer patients not flagged) | 0.806 (29 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.999 (sensitivity + specificity - 1 = 0.846)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 0.861)

## Operating point: candidates with score >= 0.995954 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 191 / 257 |
| False positives (per case) | 25 (0.147) |
| Recall / precision / F1 | 0.743 / 0.884 / 0.808 |
| Recall, lesions < 20 mm (n = 78) | 0.474 |
| Dice: mean over cases with targets / pooled voxels | 0.752 / 0.820 |
| Dice: mean over found lesions | 0.766 |

Best-F1 threshold on this set: 0.926 (F1 0.813). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.630 | 0.495–0.763 |
| sens_lt20_at_0.5fp | 0.628 | 0.490–0.766 |
| sens_lt20_at_1fp | 0.641 | 0.500–0.786 |
| sens_lt20_at_2fp | 0.654 | 0.522–0.797 |
| froc_mean_all | 0.803 | 0.721–0.882 |
| ap_all | 0.782 | 0.701–0.867 |
| patient_auroc | 0.962 | 0.919–0.994 |
| patient_sensitivity | 0.985 | 0.957–1.000 |
| patient_specificity | 0.806 | 0.667–0.929 |
| recall_at_thr | 0.743 | 0.656–0.844 |
| precision_at_thr | 0.884 | 0.838–0.928 |
| f1_at_thr | 0.808 | 0.750–0.867 |
| dice_case_mean | 0.752 | 0.720–0.782 |
