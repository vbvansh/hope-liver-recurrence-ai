# Scorer results

Scorer 1.0 (2026-11-27) · cases 85 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 283, FP_duplicate 1, TP 113, neutral 13, unverifiable 289

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.600 | 0.733 | 0.767 | 0.767 | 0.800 | 0.800 | 0.800 | 0.752 |
| 20-29 | 20 | 0.800 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.886 |
| >=30 | 77 | 0.883 | 0.909 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.915 |
| <20 | 30 | 0.600 | 0.733 | 0.767 | 0.767 | 0.800 | 0.800 | 0.800 | 0.752 |
| all | 127 | 0.803 | 0.866 | 0.882 | 0.882 | 0.890 | 0.890 | 0.890 | 0.872 |

AP (all lesions): 0.864

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.633 | 0.767 | 0.767 | 0.800 | 0.800 | 0.800 | 0.800 | 0.767 |
| 20-29 | 20 | 0.800 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.886 |
| >=30 | 77 | 0.896 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.918 |
| <20 | 30 | 0.633 | 0.767 | 0.767 | 0.800 | 0.800 | 0.800 | 0.800 | 0.767 |
| all | 127 | 0.819 | 0.882 | 0.882 | 0.890 | 0.890 | 0.890 | 0.890 | 0.877 |

AP (all lesions): 0.866

Patient AUROC: 0.723

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.752 | 0.594–0.924 |
| sens_lt20_at_0.5fp | 0.767 | 0.606–0.950 |
| sens_lt20_at_1fp | 0.767 | 0.606–0.950 |
| sens_lt20_at_2fp | 0.800 | 0.630–0.958 |
| froc_mean_all | 0.872 | 0.809–0.937 |
| ap_all | 0.864 | 0.800–0.930 |
| patient_auroc | 0.723 | 0.563–0.868 |
