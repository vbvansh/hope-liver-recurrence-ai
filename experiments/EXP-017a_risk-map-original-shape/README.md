# EXP-017a: Where will the cancer come back? The risk map again, last scan in its original shape

| Field | Value |
|---|---|
| ID | EXP-017a (track 2) |
| Owner | data-lead (idea: 2026-12-31) |
| Status | **done 2026-12-31: rule met** (job 8157234) <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-31 / 2026-12-31 |
| Parent experiment | EXP-017 (risk map 0.844 against 0.758 for the simple rule, training + validation patients) |
| Data | the patients of EXP-016a whose cancer came back, every contrast phase; first learning step: all training pairs with a new tumour |
| Split evaluated | five-fold over training + validation patients, then the test patients |

## 1. Question

Does the gain of EXP-017 stay (a) when the clean scan is read in its ORIGINAL shape, and (b) with more patients?

In EXP-017 the clean scan had been bent onto the later scan. That bending could give away where the later tumour is.

## 2. What changes

Only what the encoder reads: the last scan as it was taken. The places (tumour centres and random liver places, both in the same way) are carried back onto it with the stored alignment. Depth, position and darkness are measured on the last scan too. Learning, methods and settings are those of EXP-017.

## 3. Evaluation (written 2026-12-31, before the run)

| Measure (mean per patient) | Must beat | Yes when |
|---|---|---|
| **AUROC: places of returning tumours against random liver places** | simple rule "near the original place", on the same places | risk map − rule: 95 % interval above 0 on training + validation |
| Share of the returning tumours inside the riskiest 10 % of the liver | the same | reported |

| Result | Next |
|---|---|
| met | the finding of EXP-017 stands; goes into the paper |
| not met | the gain of EXP-017 came from the bending: not claimed; report the simple rule |

Also shown: only the tumours whose place was NOT already dark on the last scan (prediction, not early finding); local / elsewhere; the test patients.

## 4. How to run

```
qsub -N hope_17a -hold_jid hope_coh_build experiments/EXP-017a_risk-map-original-shape/run.sh
```

## 5. Results (`results/first.md`)

| AUROC (mean per patient) | Training + validation, five-fold, 99 patients | Test, 22 patients |
|---|---|---|
| Simple rule "near the original place" | 0.751 | 0.782 |
| Scan only | 0.819 | 0.786 |
| **Risk map: scan + memory map** | **0.850** | **0.833** |
| Risk map − rule | **+0.100 (+0.063 to +0.136)** | +0.051 (−0.032 to +0.128) |
| Returning tumours inside the riskiest 10 %, rule / risk map | 0.550 / 0.676 (+0.126, +0.078 to +0.183) | 0.506 / 0.643 (+0.137, −0.005 to +0.287) |
| Elsewhere than the original place, rule / risk map | 0.490 / 0.727 | 0.539 / 0.721 |
| Only places not already dark, risk map − rule | +0.085 (+0.049 to +0.121) | +0.049 (−0.047 to +0.139) |

**Rule met: the gain of EXP-017 does not come from the bending.** It also stays without the 148 of 879 places that were already dark. On the 22 test patients the difference points the same way but is not proven. Before a claim in the paper: a literature check, labels checked by a doctor.

## 6. Tests before the first run (2026-12-31)

Brightness of the original scan at the carried places against the bent scan at the same places: correlation 0.997 to 0.999, median difference below 1 HU (4 pairs, two of them with another contrast phase); learning and both tables run on eight real pairs.

## 7. Files

- `risk_map_a.py` (uses `../EXP-017_risk-map/risk_map.py`), `run.sh`

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
