# Scorer results

Scorer 1.3 (2026-12-14) · cases 170 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 567, FP_duplicate 1, TP 225, neutral 82, unverifiable 356

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.590 | 0.718 | 0.744 | 0.756 | 0.782 | 0.795 | 0.795 | 0.740 |
| 20-29 | 50 | 0.820 | 0.900 | 0.940 | 0.940 | 0.940 | 0.940 | 0.940 | 0.917 |
| >=30 | 129 | 0.876 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.896 |
| <20 | 78 | 0.590 | 0.718 | 0.744 | 0.756 | 0.782 | 0.795 | 0.795 | 0.740 |
| all | 257 | 0.778 | 0.844 | 0.860 | 0.864 | 0.872 | 0.875 | 0.875 | 0.853 |

AP (all lesions): 0.842

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.679 | 0.744 | 0.756 | 0.782 | 0.795 | 0.795 | 0.795 | 0.764 |
| 20-29 | 50 | 0.860 | 0.940 | 0.940 | 0.940 | 0.940 | 0.940 | 0.940 | 0.929 |
| >=30 | 129 | 0.891 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.898 |
| <20 | 78 | 0.679 | 0.744 | 0.756 | 0.782 | 0.795 | 0.795 | 0.795 | 0.764 |
| all | 257 | 0.821 | 0.860 | 0.864 | 0.872 | 0.875 | 0.875 | 0.875 | 0.863 |

AP (all lesions): 0.846

Patient AUROC: 0.968 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998569

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.933 (125 / 134) |
| Specificity (no-cancer patients not flagged) | 0.917 (33 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.998 (sensitivity + specificity - 1 = 0.879)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.993361 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 202 / 257 |
| False positives (per case) | 22 (0.129) |
| Recall / precision / F1 | 0.786 / 0.902 / 0.840 |
| Recall, lesions < 20 mm (n = 78) | 0.615 |
| Dice: mean over cases with targets / pooled voxels | 0.755 / 0.811 |
| Dice: mean over found lesions | 0.772 |

Best-F1 threshold on this set: 0.984 (F1 0.856). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.740 | 0.613–0.866 |
| sens_lt20_at_0.5fp | 0.744 | 0.600–0.879 |
| sens_lt20_at_1fp | 0.756 | 0.613–0.886 |
| sens_lt20_at_2fp | 0.782 | 0.667–0.892 |
| froc_mean_all | 0.853 | 0.785–0.922 |
| ap_all | 0.842 | 0.772–0.909 |
| patient_auroc | 0.968 | 0.925–0.997 |
| patient_sensitivity | 0.933 | 0.889–0.970 |
| patient_specificity | 0.917 | 0.818–1.000 |
| recall_at_thr | 0.786 | 0.702–0.874 |
| precision_at_thr | 0.902 | 0.853–0.945 |
| f1_at_thr | 0.840 | 0.787–0.888 |
| dice_case_mean | 0.755 | 0.722–0.788 |
