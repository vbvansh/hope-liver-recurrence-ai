# EXP-009a: choice of the judge's weight w (validation only)

Spotter EXP-005, judge EXP-001; score = (1 - w) x spotter + w x judge; patient score from the judge. Rule (fixed before the run): best mean of FROC mean < 20 mm and AP; ties within 0.001 -> smaller w.

| w | FROC mean < 20 mm | AP all | Mean (rule) | FROC mean all | Patient AUROC |
|---|---|---|---|---|---|
| 0 | 0.752 | 0.831 | 0.791 | 0.867 | 0.994 |
| 0.25 | 0.767 | 0.841 | 0.804 | 0.871 | 0.994 |
| 0.5 | 0.762 | 0.854 | 0.808 | 0.870 | 0.994 |
| 0.75 (chosen) | 0.762 | 0.860 | 0.811 | 0.867 | 0.994 |
| 1 | 0.733 | 0.818 | 0.776 | 0.859 | 0.994 |
