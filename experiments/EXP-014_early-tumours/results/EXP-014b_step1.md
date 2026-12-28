# EXP-014 part B, step 1: can a judge pick the early places by shape? (60 places, 31 patients, validation; counts only)

| Score | "Tumour" (10) against all others (50) | Rule: lower end above 0.5 | Among the early places (10 against 20) | Early against healthy (30 against 30) |
|---|---|---|---|---|
| **Judge of paper B (main)** | 0.84 (0.62 to 0.98) | yes | 0.77 (0.54 to 0.95) | 0.76 (0.63 to 0.88) |
| Judges of paper A (never saw CancerVerse) | 0.51 (0.29 to 0.72) | no | 0.44 (0.20 to 0.69) | 0.59 (0.44 to 0.72) |
| darkness only | 0.61 (0.44 to 0.78) | no | 0.59 (0.39 to 0.82) | 0.55 (0.39 to 0.70) |

Picking limit: the lowest score with at least 60 % of the early places above it called tumour (at least 6 places).

| Score | Limit | Early places above it | called tumour | healthy places above it | of all 10 "tumour" places kept |
|---|---|---|---|---|---|
| Judge of paper B | 0.4087 | 11 of 30 | 7 (64 %) | 0 of 30 | 7 |
| Judges of paper A | none reaches 60 % | | | | |
| darkness only | none reaches 60 % | | | | |
