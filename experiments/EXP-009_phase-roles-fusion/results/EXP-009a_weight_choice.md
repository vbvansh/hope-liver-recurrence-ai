# EXP-009a: choice of the judge's weight w (validation only)

Spotter EXP-005, judge EXP-001; score = (1 - w) x spotter + w x judge; patient score from the judge. Rule (fixed before the run): best mean of FROC mean < 20 mm and AP; ties within 0.001 -> smaller w.

| w | FROC mean < 20 mm | AP all | Mean (rule) | FROC mean all | Patient AUROC |
|---|---|---|---|---|---|
| 0 | 0.808 | 0.799 | 0.803 | 0.869 | 0.994 |
| 0.25 | 0.830 | 0.812 | 0.821 | 0.874 | 0.994 |
| 0.5 | 0.813 | 0.846 | 0.830 | 0.870 | 0.994 |
| 0.75 (chosen) | 0.819 | 0.856 | 0.837 | 0.872 | 0.994 |
| 1 | 0.780 | 0.824 | 0.802 | 0.860 | 0.994 |
