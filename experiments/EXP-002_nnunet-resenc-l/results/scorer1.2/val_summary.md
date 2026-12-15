# Scorer results

Scorer 1.2 (2026-11-30) · cases 85 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 152, FP_duplicate 1, TP 110, neutral 8, unverifiable 171

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.633 | 0.733 | 0.733 | 0.733 | 0.733 | 0.733 | 0.733 | 0.719 |
| 20-29 | 20 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 |
| >=30 | 77 | 0.909 | 0.909 | 0.909 | 0.909 | 0.922 | 0.922 | 0.922 | 0.915 |
| <20 | 30 | 0.633 | 0.733 | 0.733 | 0.733 | 0.733 | 0.733 | 0.733 | 0.719 |
| all | 127 | 0.835 | 0.858 | 0.858 | 0.858 | 0.866 | 0.866 | 0.866 | 0.858 |

AP (all lesions): 0.848

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.633 | 0.733 | 0.733 | 0.733 | 0.733 | 0.733 | 0.733 | 0.719 |
| 20-29 | 20 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 |
| >=30 | 77 | 0.909 | 0.909 | 0.909 | 0.922 | 0.922 | 0.922 | 0.922 | 0.917 |
| <20 | 30 | 0.633 | 0.733 | 0.733 | 0.733 | 0.733 | 0.733 | 0.733 | 0.719 |
| all | 127 | 0.835 | 0.858 | 0.858 | 0.866 | 0.866 | 0.866 | 0.866 | 0.859 |

AP (all lesions): 0.850

Patient AUROC: 0.995 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998045

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.947 (18 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 1.000 (sensitivity + specificity - 1 = 0.939)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.947)

## Operating point: candidates with score >= 0.967246 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 108 / 127 |
| False positives (per case) | 11 (0.129) |
| Recall / precision / F1 | 0.850 / 0.908 / 0.878 |
| Recall, lesions < 20 mm (n = 30) | 0.700 |
| Dice: mean over cases with targets / pooled voxels | 0.793 / 0.899 |
| Dice: mean over found lesions | 0.775 |

Best-F1 threshold on this set: 0.967 (F1 0.878). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.719 | 0.540–0.900 |
| sens_lt20_at_0.5fp | 0.733 | 0.552–0.905 |
| sens_lt20_at_1fp | 0.733 | 0.560–0.905 |
| sens_lt20_at_2fp | 0.733 | 0.560–0.905 |
| froc_mean_all | 0.858 | 0.788–0.934 |
| ap_all | 0.848 | 0.777–0.928 |
| patient_auroc | 0.995 | 0.982–1.000 |
| patient_sensitivity | 0.955 | 0.899–1.000 |
| patient_specificity | 0.947 | 0.833–1.000 |
| recall_at_thr | 0.850 | 0.785–0.925 |
| precision_at_thr | 0.908 | 0.849–0.964 |
| f1_at_thr | 0.878 | 0.824–0.935 |
| dice_case_mean | 0.793 | 0.761–0.824 |
