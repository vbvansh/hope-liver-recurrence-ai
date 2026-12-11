# Scorer results

Scorer 1.2 (2026-11-30) · cases 170 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 163, FP_duplicate 2, TP 264, neutral 35, unverifiable 153

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.632 | 0.770 | 0.805 | 0.816 | 0.816 | 0.816 | 0.816 | 0.782 |
| 20-29 | 55 | 0.818 | 0.909 | 0.909 | 0.909 | 0.909 | 0.909 | 0.909 | 0.896 |
| >=30 | 154 | 0.909 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.926 |
| <20 | 87 | 0.632 | 0.770 | 0.805 | 0.816 | 0.816 | 0.816 | 0.816 | 0.782 |
| all | 296 | 0.811 | 0.878 | 0.889 | 0.892 | 0.892 | 0.892 | 0.892 | 0.878 |

AP (all lesions): 0.866

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.713 | 0.805 | 0.805 | 0.816 | 0.816 | 0.816 | 0.816 | 0.798 |
| 20-29 | 55 | 0.891 | 0.909 | 0.909 | 0.909 | 0.909 | 0.909 | 0.909 | 0.906 |
| >=30 | 154 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 | 0.929 |
| <20 | 87 | 0.713 | 0.805 | 0.805 | 0.816 | 0.816 | 0.816 | 0.816 | 0.798 |
| all | 296 | 0.858 | 0.889 | 0.889 | 0.892 | 0.892 | 0.892 | 0.892 | 0.886 |

AP (all lesions): 0.868

Patient AUROC: 0.973 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999119

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.933 (125 / 134) |
| Specificity (no-cancer patients not flagged) | 0.944 (34 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.998 (sensitivity + specificity - 1 = 0.915)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.944)

## Operating point: candidates with score >= 0.983395 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 240 / 296 |
| False positives (per case) | 22 (0.129) |
| Recall / precision / F1 | 0.811 / 0.916 / 0.860 |
| Recall, lesions < 20 mm (n = 87) | 0.632 |
| Dice: mean over cases with targets / pooled voxels | 0.782 / 0.858 |
| Dice: mean over found lesions | 0.788 |

Best-F1 threshold on this set: 0.944 (F1 0.885). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.782 | 0.691–0.872 |
| sens_lt20_at_0.5fp | 0.805 | 0.720–0.882 |
| sens_lt20_at_1fp | 0.816 | 0.741–0.886 |
| sens_lt20_at_2fp | 0.816 | 0.748–0.887 |
| froc_mean_all | 0.878 | 0.833–0.926 |
| ap_all | 0.866 | 0.818–0.913 |
| patient_auroc | 0.973 | 0.930–1.000 |
| patient_sensitivity | 0.933 | 0.889–0.970 |
| patient_specificity | 0.944 | 0.857–1.000 |
| recall_at_thr | 0.811 | 0.738–0.885 |
| precision_at_thr | 0.916 | 0.876–0.953 |
| f1_at_thr | 0.860 | 0.814–0.904 |
| dice_case_mean | 0.782 | 0.754–0.809 |
