# EXP-015: expect, then compare (validation pairs only; counts and statistics only)

## Question 1: is a new tumour a surprise? (419 new tumours < 20 mm, 70289 spots on nothing, 654 on old tumours, 81 patients)

| Score of a spot | New tumour against nothing, AUROC (95 %) | New against old tumour |
|---|---|---|
| **surprise: real - expected** | 0.944 (0.921 to 0.961) | 0.840 |
| surprise without the earlier scan | 0.954 (0.939 to 0.967) | 0.541 |
| plain difference: later - earlier scan | 0.790 (0.699 to 0.855) | 0.750 |

Surprise - plain difference: +0.153 (+0.088 to +0.248). Surprise - surprise without the earlier scan: -0.010 (-0.028 to +0.004).

**Rule 1 (both intervals above 0): not met.**

## Question 2, main view: 138 pairs, 60 patients

| Method | FROC < 20 mm | FROC all | Sensitivity < 20 mm at 1 false alarm per pair | Pairs without a new tumour with a false alarm |
|---|---|---|---|---|
| model B alone | 0.6115 | 0.5986 | 0.703 | 21 of 44 |
| model B + expect judge, seed 1 | 0.6869 | 0.6670 | 0.733 | 8 of 44 |
| model B + expect judge, seed 2 | 0.6944 | 0.6745 | 0.736 | 11 of 44 |
| model B + expect judge, seed 3 | 0.6909 | 0.6706 | 0.744 | 9 of 44 |
| model B + compare judge, seed 1 | 0.6913 | 0.6717 | 0.736 | 8 of 44 |
| model B + compare judge, seed 2 | 0.6841 | 0.6663 | 0.736 | 11 of 44 |
| model B + compare judge, seed 3 | 0.6980 | 0.6774 | 0.739 | 6 of 44 |
| model B + EXP-013's helper (best so far) | 0.6925 | 0.6724 | 0.736 | 11 of 44 |

| Difference, FROC < 20 mm | Value | 95 % interval over patients |
|---|---|---|
| **expect - compare (mean of the seeds): the rule** | -0.0004 | -0.009 to +0.009 |
| expect - model B alone | +0.0792 | +0.047 to +0.103 |
| expect - best method so far | -0.0017 | -0.015 to +0.007 |

**Rule 2 (interval of expect - compare above 0): not met.**

## With the clean pairs (shown only): 198 pairs, 81 patients

| Method | FROC < 20 mm | FROC all | Sensitivity < 20 mm at 1 false alarm per pair | Pairs without a new tumour with a false alarm |
|---|---|---|---|---|
| model B alone | 0.5226 | 0.5091 | 0.594 | 44 of 82 |
| model B + expect judge, seed 1 | 0.5602 | 0.5379 | 0.652 | 29 of 82 |
| model B + expect judge, seed 2 | 0.5677 | 0.5459 | 0.656 | 22 of 82 |
| model B + expect judge, seed 3 | 0.5706 | 0.5479 | 0.650 | 26 of 82 |
| model B + compare judge, seed 1 | 0.5645 | 0.5442 | 0.648 | 21 of 82 |
| model B + compare judge, seed 2 | 0.5605 | 0.5409 | 0.642 | 32 of 82 |
| model B + compare judge, seed 3 | 0.5585 | 0.5389 | 0.652 | 25 of 82 |
| model B + EXP-013's helper (best so far) | 0.5694 | 0.5479 | 0.660 | 32 of 82 |

| Difference, FROC < 20 mm | Value | 95 % interval over patients |
|---|---|---|
| **expect - compare (mean of the seeds): the rule** | +0.0050 | -0.007 to +0.011 |
| expect - model B alone | +0.0436 | -0.007 to +0.075 |
| expect - best method so far | -0.0033 | -0.014 to +0.005 |

