# EXP-009b: choice of the judge's weight w (validation only)

Spotter EXP-001, judge EXP-006; score = (1 - w) x spotter + w x judge; patient score from the judge. Rule (fixed before the run): best mean of FROC mean < 20 mm and AP; ties within 0.001 -> smaller w.

| w | FROC mean < 20 mm | AP all | Mean (rule) | FROC mean all | Patient AUROC |
|---|---|---|---|---|---|
| 0 | 0.758 | 0.867 | 0.813 | 0.879 | 0.998 |
| 0.25 | 0.758 | 0.869 | 0.814 | 0.881 | 0.998 |
| 0.5 (chosen) | 0.764 | 0.869 | 0.816 | 0.881 | 0.998 |
| 0.75 | 0.758 | 0.869 | 0.813 | 0.879 | 0.998 |
| 1 | 0.720 | 0.833 | 0.776 | 0.856 | 0.998 |
