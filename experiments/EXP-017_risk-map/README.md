# EXP-017: Where will the liver cancer come back? A risk map on the clean scan after treatment

| Field | Value |
|---|---|
| ID | EXP-017 |
| Owner | data-lead |
| Status | **first run done 2026-12-31: rule met on training + validation patients; one control still open** <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-30 / – |
| Parent experiment | EXP-016 (encoder, memory map), EXP-014 (31 % of the new small tumours were already dark one scan earlier) |
| Data | CancerVerse round 2. Pairs "cancer, clean, cancer again": training 84 pairs (69 patients), validation 11 (10), test 22 (18). Learning first from all training pairs with a new tumour (875 pairs) |
| Split evaluated | five-fold over the training + validation patients for every choice, then the test set |

## 1. Question

After treatment the scan is clean. Can we say WHERE in the liver the cancer will come back?

Not the question IF it comes back: from the history alone that is hardly predictable here (AUROC at most 0.60, 123 patients), and many papers answer it per patient.

## 2. Architecture

The clean scan (last scan) goes through EXP-016's encoder, which stays fixed. The memory map (places where cancer was) joins it as distances. Only a small new part is trained (one hidden layer), because there are few recurrences. Output: a score for every place in the liver (risk map).

**Change on 2026-12-31, before the first run:** the encoder is the one after the PRACTICE step, not after the tumour training. The tumour training used the same training patients, so a five-fold test on them would look better than it is. The practice step never saw a tumour label.

| Step | What |
|---|---|
| Features | 768 encoder values at the places of the new tumours and at 300 random liver places per pair; the new scan is never read |
| Learning | first all training pairs with a new tumour, then the recurrence pairs; the network learns to rank tumour places above random places of the same liver; three repeats, averaged |
| Compared | simple rule; places only (no scan); scan only (no memory map); scan + memory map |

All settings were fixed before the first run. The simple rule is measured again on exactly the same places.

## 3. Evaluation (written 2026-12-30, before any code)

| Measure (mean per patient) | Simple rule "near the original place", training + validation, 53 patients |
|---|---|
| AUROC: places of returning tumours against random liver places | **0.78** (0.73 to 0.84) |
| Share of the returning tumours inside the 10 % of the liver with the highest risk | **57 %** (49 to 67); chance 10 % |

| Result | Next |
|---|---|
| risk map − simple rule: AUROC interval above 0 | finding for the paper, then the test set |
| interval includes 0 | stop: the clean scan shows no more than the original place does; report the simple rule as the finding |

Always shown: with / without the scan, with / without the memory map; local and elsewhere separately.
Known limits: few patients; EXP-014 found only about 1 in 10 early tumours recognisable; the literature check (is a map of WHERE new for the liver?) must be complete before any claim.
**Decision by 22 January 2027.**

## 4. Results (first run, 2026-12-31; `results/risk_map_first.md`)

| | Training + validation, five-fold, 68 patients | Test, 14 patients |
|---|---|---|
| Simple rule, AUROC | 0.758 | 0.718 |
| Places only (no scan) | 0.780 | 0.715 |
| Scan only (no memory map) | 0.819 | 0.756 |
| **Risk map: scan + memory map** | **0.844** | **0.813** |
| Risk map − rule | **+0.086 (+0.044 to +0.130)** | +0.095 (−0.007 to +0.206) |
| Returning tumours inside the riskiest 10 % of the liver, rule / risk map | 0.547 / 0.675 (+0.128, +0.059 to +0.194) | 0.436 / 0.658 (+0.222, +0.057 to +0.418) |
| Elsewhere than the old place, rule / risk map | 0.514 / 0.715 | 0.485 / 0.647 |

**Rule of section 3: met.** The clean scan shows more than the old place does; the gain is the same size on the test patients, but with 14 patients its AUROC interval just includes 0.
Five test patients without a known earlier place: scan only 0.417 (no better than guessing).

## 5. What we learned, and the control before any claim

(1) Places of a later recurrence look different on the scan before, also far from the old place. (2) Two harmless-looking reasons must be excluded first: (a) **the last scan was bent onto the new one**, so its shape could give away the later tumour. Control, written before it is run: read the last scan in its ORIGINAL shape and map the places back; the gain over the rule must stay (interval above 0 on training + validation). (b) The tumour may already have been visible and only not outlined (EXP-014: 31 % of the new small tumours were already dark). That would still be useful, but it is early finding, not prediction: show the result without the already dark places.

## 6. Files and how to run

```
qsub -N hope_e17 experiments/EXP-017_risk-map/run.sh
```
- `risk_map.py`: features, learning, table; `run.sh`: the job (one GPU)
- Tests (2026-12-31): encoder values at the places equal those of the whole scan (median difference 0.0001); switching the new scan off changes nothing; tumour places lie in new tumours (27 of 27); distances recounted; planted signal found (scan only 0.727); without a signal 0.509 on average over seven repeats (0.489 to 0.527, standard error of one repeat 0.03), also when a patient has pairs in both learning steps: no leak

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
