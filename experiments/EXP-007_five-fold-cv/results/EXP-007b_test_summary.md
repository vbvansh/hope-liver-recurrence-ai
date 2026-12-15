# Scorer results

Scorer 1.3 (2026-12-14) · cases 170 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 242, FP_duplicate 3, TP 228, neutral 77, unverifiable 246

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.692 | 0.756 | 0.782 | 0.821 | 0.846 | 0.846 | 0.846 | 0.799 |
| 20-29 | 50 | 0.820 | 0.840 | 0.840 | 0.840 | 0.860 | 0.860 | 0.860 | 0.846 |
| >=30 | 129 | 0.915 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.921 |
| <20 | 78 | 0.692 | 0.756 | 0.782 | 0.821 | 0.846 | 0.846 | 0.846 | 0.799 |
| all | 257 | 0.829 | 0.856 | 0.864 | 0.875 | 0.887 | 0.887 | 0.887 | 0.869 |

AP (all lesions): 0.852

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.705 | 0.782 | 0.821 | 0.846 | 0.846 | 0.846 | 0.846 | 0.813 |
| 20-29 | 50 | 0.820 | 0.840 | 0.840 | 0.860 | 0.860 | 0.860 | 0.860 | 0.849 |
| >=30 | 129 | 0.915 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.921 |
| <20 | 78 | 0.705 | 0.782 | 0.821 | 0.846 | 0.846 | 0.846 | 0.846 | 0.813 |
| all | 257 | 0.833 | 0.864 | 0.875 | 0.887 | 0.887 | 0.887 | 0.887 | 0.874 |

AP (all lesions): 0.857

Patient AUROC: 0.953 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.99509

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.940 (126 / 134) |
| Specificity (no-cancer patients not flagged) | 0.944 (34 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.995 (sensitivity + specificity - 1 = 0.892)
- best specificity while flagging >= 0.95 of cancer patients: 0.989 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.995351 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 197 / 257 |
| False positives (per case) | 12 (0.071) |
| Recall / precision / F1 | 0.767 / 0.943 / 0.845 |
| Recall, lesions < 20 mm (n = 78) | 0.564 |
| Dice: mean over cases with targets / pooled voxels | 0.739 / 0.833 |
| Dice: mean over found lesions | 0.786 |

Best-F1 threshold on this set: 0.969 (F1 0.870). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.799 | 0.711–0.881 |
| sens_lt20_at_0.5fp | 0.782 | 0.702–0.871 |
| sens_lt20_at_1fp | 0.821 | 0.747–0.903 |
| sens_lt20_at_2fp | 0.846 | 0.759–0.922 |
| froc_mean_all | 0.869 | 0.821–0.914 |
| ap_all | 0.852 | 0.805–0.900 |
| patient_auroc | 0.953 | 0.891–0.995 |
| patient_sensitivity | 0.940 | 0.897–0.978 |
| patient_specificity | 0.944 | 0.857–1.000 |
| recall_at_thr | 0.767 | 0.695–0.841 |
| precision_at_thr | 0.943 | 0.908–0.973 |
| f1_at_thr | 0.845 | 0.797–0.897 |
| dice_case_mean | 0.739 | 0.699–0.778 |
