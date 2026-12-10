# Scorer results

Scorer 1.2 (2026-11-30) · cases 85 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 283, FP_duplicate 1, TP 113, neutral 13, unverifiable 289

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.667 | 0.700 | 0.733 | 0.800 | 0.800 | 0.800 | 0.800 | 0.757 |
| 20-29 | 20 | 0.800 | 0.850 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.879 |
| >=30 | 77 | 0.883 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.917 |
| <20 | 30 | 0.667 | 0.700 | 0.733 | 0.800 | 0.800 | 0.800 | 0.800 | 0.757 |
| all | 127 | 0.819 | 0.858 | 0.874 | 0.890 | 0.890 | 0.890 | 0.890 | 0.873 |

AP (all lesions): 0.865

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.667 | 0.733 | 0.767 | 0.800 | 0.800 | 0.800 | 0.800 | 0.767 |
| 20-29 | 20 | 0.800 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.886 |
| >=30 | 77 | 0.909 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.920 |
| <20 | 30 | 0.667 | 0.733 | 0.767 | 0.800 | 0.800 | 0.800 | 0.800 | 0.767 |
| all | 127 | 0.835 | 0.874 | 0.882 | 0.890 | 0.890 | 0.890 | 0.890 | 0.879 |

AP (all lesions): 0.868

Patient AUROC: 0.998 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999355

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 1.000 (19 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.999 (sensitivity + specificity - 1 = 0.970)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 1.000)

## Operating point: candidates with score >= 0.989982 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 106 / 127 |
| False positives (per case) | 11 (0.129) |
| Recall / precision / F1 | 0.835 / 0.906 / 0.869 |
| Recall, lesions < 20 mm (n = 30) | 0.667 |
| Dice: mean over cases with targets / pooled voxels | 0.785 / 0.890 |
| Dice: mean over found lesions | 0.781 |

Best-F1 threshold on this set: 0.990 (F1 0.869). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.757 | 0.589–0.924 |
| sens_lt20_at_0.5fp | 0.733 | 0.577–0.923 |
| sens_lt20_at_1fp | 0.800 | 0.625–0.958 |
| sens_lt20_at_2fp | 0.800 | 0.647–0.962 |
| froc_mean_all | 0.873 | 0.809–0.937 |
| ap_all | 0.865 | 0.803–0.929 |
| patient_auroc | 0.998 | 0.993–1.000 |
| patient_sensitivity | 0.955 | 0.903–1.000 |
| patient_specificity | 1.000 | 1.000–1.000 |
| recall_at_thr | 0.835 | 0.767–0.906 |
| precision_at_thr | 0.906 | 0.860–0.951 |
| f1_at_thr | 0.869 | 0.822–0.918 |
| dice_case_mean | 0.785 | 0.752–0.815 |
