# EXP-009b: choice of the judge's weight w (validation only)

Spotter EXP-001, judge EXP-006; score = (1 - w) x spotter + w x judge; patient score from the judge. Rule (fixed before the run): best mean of FROC mean < 20 mm and AP; ties within 0.001 -> smaller w.

| w | FROC mean < 20 mm | AP all | Mean (rule) | FROC mean all | Patient AUROC |
|---|---|---|---|---|---|
| 0 | 0.752 | 0.864 | 0.808 | 0.872 | 0.998 |
| 0.25 | 0.752 | 0.866 | 0.809 | 0.873 | 0.998 |
| 0.5 (chosen) | 0.757 | 0.865 | 0.811 | 0.873 | 0.998 |
| 0.75 | 0.752 | 0.865 | 0.809 | 0.872 | 0.998 |
| 1 | 0.710 | 0.833 | 0.771 | 0.849 | 0.998 |
