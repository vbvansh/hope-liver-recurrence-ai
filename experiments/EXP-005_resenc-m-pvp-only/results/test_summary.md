# Scorer results

Scorer 1.3 (2026-12-14) · cases 170 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 588, FP_duplicate 3, TP 225, neutral 73, unverifiable 547

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.603 | 0.731 | 0.808 | 0.808 | 0.833 | 0.846 | 0.846 | 0.782 |
| 20-29 | 50 | 0.760 | 0.820 | 0.820 | 0.820 | 0.860 | 0.860 | 0.860 | 0.829 |
| >=30 | 129 | 0.884 | 0.891 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.896 |
| <20 | 78 | 0.603 | 0.731 | 0.808 | 0.808 | 0.833 | 0.846 | 0.846 | 0.782 |
| all | 257 | 0.774 | 0.829 | 0.856 | 0.856 | 0.872 | 0.875 | 0.875 | 0.848 |

AP (all lesions): 0.792

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.603 | 0.782 | 0.808 | 0.833 | 0.846 | 0.846 | 0.846 | 0.795 |
| 20-29 | 50 | 0.760 | 0.820 | 0.820 | 0.860 | 0.860 | 0.860 | 0.860 | 0.834 |
| >=30 | 129 | 0.884 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.897 |
| <20 | 78 | 0.603 | 0.782 | 0.808 | 0.833 | 0.846 | 0.846 | 0.846 | 0.795 |
| all | 257 | 0.774 | 0.848 | 0.856 | 0.872 | 0.875 | 0.875 | 0.875 | 0.854 |

AP (all lesions): 0.796

Patient AUROC: 0.933 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.995672

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.925 (124 / 134) |
| Specificity (no-cancer patients not flagged) | 0.944 (34 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.996 (sensitivity + specificity - 1 = 0.870)
- best specificity while flagging >= 0.95 of cancer patients: 0.991 (sensitivity 0.955, specificity 0.833)

## Operating point: candidates with score >= 0.996715 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 192 / 257 |
| False positives (per case) | 16 (0.094) |
| Recall / precision / F1 | 0.747 / 0.923 / 0.826 |
| Recall, lesions < 20 mm (n = 78) | 0.551 |
| Dice: mean over cases with targets / pooled voxels | 0.729 / 0.821 |
| Dice: mean over found lesions | 0.783 |

Best-F1 threshold on this set: 0.979 (F1 0.843). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.782 | 0.684–0.872 |
| sens_lt20_at_0.5fp | 0.808 | 0.714–0.893 |
| sens_lt20_at_1fp | 0.808 | 0.716–0.893 |
| sens_lt20_at_2fp | 0.833 | 0.742–0.917 |
| froc_mean_all | 0.848 | 0.791–0.907 |
| ap_all | 0.792 | 0.729–0.860 |
| patient_auroc | 0.933 | 0.861–0.988 |
| patient_sensitivity | 0.925 | 0.876–0.969 |
| patient_specificity | 0.944 | 0.857–1.000 |
| recall_at_thr | 0.747 | 0.677–0.822 |
| precision_at_thr | 0.923 | 0.884–0.961 |
| f1_at_thr | 0.826 | 0.779–0.875 |
| dice_case_mean | 0.729 | 0.685–0.773 |
