# EXP-017: Where will the liver cancer come back? A risk map on the clean scan after treatment

| Field | Value |
|---|---|
| ID | EXP-017 |
| Owner | data-lead |
| Status | **planned** (accepted by the data lead 2026-12-30; starts after EXP-016's encoder is trained) <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-30 / – |
| Parent experiment | EXP-016 (encoder, memory map), EXP-014 (31 % of the new small tumours were already dark one scan earlier) |
| Data | CancerVerse round 2. Pairs "cancer, clean, cancer again": training 84 pairs (69 patients), validation 11 (10), test 22 (18). Learning first from all training pairs with a new tumour (875 pairs) |
| Split evaluated | five-fold over the training + validation patients for every choice, then the test set |

## 1. Question

After treatment the scan is clean. Can we say WHERE in the liver the cancer will come back?

Not the question IF it comes back: from the history alone that is hardly predictable here (AUROC at most 0.60, 123 patients), and many papers answer it per patient.

## 2. Architecture

The clean scan goes through EXP-016's trained encoder, which stays fixed. The memory map (places where cancer was) joins it. Only a small new part is trained, because there are few recurrences. Output: a score for every place in the liver (risk map).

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

## 4. Results

–

## 5. What we learned

–

## 6. Files

- This card only.

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
