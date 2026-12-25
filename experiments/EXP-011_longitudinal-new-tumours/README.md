# EXP-011: Longitudinal: does the earlier scan help find new liver tumours? (011a pair benchmark, 011b current vs current + earlier scan)

| Field | Value |
|---|---|
| ID | EXP-011 (runs EXP-011a = data, EXP-011b = models) |
| Owner | data-lead |
| Status | 011a done (labels frozen 2026-12-16); 011b round 1 done 2026-12-24 <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-14 / 2026-12-24 |
| Parent experiment | EXP-007 (tuned nnU-Net ResEnc M, the detector EXP-011b reuses) |
| Data | CancerVerse v1 (HCC, 522 patients) + v2 (all other liver-outline patients, 2,684, added batch by batch); standardised scans, 1 × 1 × 1 mm |
| Phases used | one contrast phase per visit (CancerVerse); main set portal-venous on both dates |
| Split evaluated | patient split inherited from CancerVerse v1 / v2 (every pair of a patient in that patient's split) |
| Code commit | see git log of this folder |
| Job IDs | – |

## 1. Question and hypothesis

On a follow-up CT, does showing the model the patient's earlier CT (aligned onto the current one) help it find **new** liver tumours, and for which sizes? Expected: a gain for small new tumours and fewer false alarms on unchanged findings; possibly no gain for large tumours.

## 2. What changes compared with the parent

EXP-011a builds the benchmark (no model). EXP-011b trains the same nnU-Net twice with one change: input = current scan only vs current scan + aligned earlier scan (2 channels).

## 3. Setup

| Item | Value |
|---|---|
| Pairs (011a step 1, `make_pairs.py`) | consecutive distinct dates of a patient (D1); sets: `main` = both scans with a counted tumour, both portal-venous (D2); `other_phase` = both with tumour, other phases (extra table); `prior_not_outlined` and `prior_fragments_only` = exploratory (D3, an empty mask is not proof of no tumour); `not_used` = later scan without labels |
| Alignment (011a step 2, to build) | earlier scan onto the current one: liver-centre shift + affine + B-spline (elastix, the release's phase-registration map) inside the current liver + 20 mm (D5); quality: liver Dice, inside-liver edge agreement, coverage; flagged pairs → pictures |
| Labels (011a step 4, to build) | per current tumour: new (> 10 mm from every aligned earlier tumour, inside the covered area), already there (IoU ≥ 0.1 or overlap ≥ 10 % of the smaller), unsure (neutral); label map 1 new / 2 already there / 3 unsure-ignore, so scorer 1.3 scores "new" directly (D4; frozen after the label pictures) |
| Detector (011b) | nnU-Net ResEnc M as in EXP-005 / 007 (one phase per input), trained twice on the same training pairs |
| Storage | warped earlier scans for the main set only (≈ 20 GB), transforms for all pairs (D7) |

Plan with all choices: `docs/notes/2026-12-14_exp011a_pair_benchmark_plan.md` (team notes, not in git).

## 4. How to run

```
# step 1 (login node, seconds): pair list -> outputs/experiments/EXP-011a/pairs/, summary copied to results/
python -I experiments/EXP-011_longitudinal-new-tumours/make_pairs.py --card experiments/EXP-011_longitudinal-new-tumours
```

## 5. Evaluation

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 14 Dec 2026; scorer 1.3)** | **Lesion level: malignant lesions only (class 1). Haemangiomas (class 2) and ignore regions (class 3) are neutral. Patient level: malignant diagnosis vs others.** For EXP-011: class 1 = **new** tumours, class 2 = already there (neutral), class 3 = unsure / ignore; second line: all current tumours (`--positive 1,2`) |
| Evaluation code and version | `evaluation/scorer.py` 1.3 |
| Lesion matching rule (fixed team rule, 26 Nov 2026) | A candidate hits a lesion when their 3D masks have IoU ≥ 0.1, matched one-to-one |
| FROC points | 1/8, 1/4, 1/2, 1, 2, 4, 8 false positives per pair |
| Size strata | < 10, 10–19, 20–29, ≥ 30 mm (native scan, voxel centres) |
| Ignore regions | class 3 never counted as true or false positive |

### EXP-011b: data, scoring and decision rule (written 23 Dec 2026, before any training)

Round 1 = CancerVerse v1 + v2 batches 1-3, main set (tumours on both dates, both portal-venous, reliable alignment): 733 training / 138 validation / 222 test pairs (340 / 60 / 104 patients, no patient in two splits); tumours on the later scans: 3,712 new, 5,649 already there, 1,547 unsure (neutral). Test-only tables without retraining: tumour appears (clean before), tumour gone (clean now), clean -> clean.

Scoring: `evaluate_011b.sh` (strict = headline, lenient, all tumours; pass marks from at most 3 validation pairs per patient; intervals by bootstrap over patients). Checked on made-up predictions with hand-computed answers.

Decision rule (written 23 Dec before training; accepted by the data lead 24 Dec 2026 before any result was opened). Main measure: strict-view FROC mean over all new tumours on the 222 test pairs, B - A, 95 % interval over patients.

| Result | Reading | Next |
|---|---|---|
| interval above 0 | the earlier scan helps | build on B (old tumour outlines as input, change image) |
| interval includes 0 | not decided by one training | look at false alarms on old tumours and at the subgroups; 5-fold check only if the difference is worth having |
| interval below 0 | the raw earlier scan hurts | find out why (alignment, time gap, tumour size) before any new model |

Always reported next to it: missed new tumours (all, < 20 mm), false alarms per pair, false alarms on already-there tumours, HCC (v1) and other cancers (v2) separately, and the three test-only tables.

## 6. Results

**011a step 1 (2026-12-14): pair list**, CancerVerse v1 (v2 added after each batch): 1,222 pairs of consecutive dates in 522 patients:

| Set | Pairs | Patients | train / val / test | Tumours on the later scans |
|---|---|---|---|---|
| main (PV → PV, tumours on both) | 250 | 104 | 166 / 51 / 33 | 1,235 |
| other_phase | 355 | 169 | 260 / 25 / 70 | 1,510 |
| prior_not_outlined (exploratory) | 161 | 116 | 121 / 15 / 25 | 563 |
| prior_fragments_only (exploratory) | 12 | 12 | 9 / 2 / 1 | 26 |
| not_used (later scan without labels) | 444 | – | – | – |

Full table: `results/EXP-011a_pairs_summary.md`. Time between the scans in the main set: median 88 days (IQR 56–120).

**011a step 2 (2026-12-15): alignment of the earlier scan onto the later one** (`align_pairs.py`, `align_pairs.sh`): 776 of 778 v1 pairs aligned (2 elastix failures, both in prior_not_outlined); the re-applied transform equals elastix's own result (0.0 HU) in every pair.

| Set | Pairs | Liver Dice: after the start shift → final (median) | Final, 10th percentile | Edge agreement inside the liver (median) | Flagged (Dice < 0.85 or coverage < 0.8) |
|---|---|---|---|---|---|
| main | 250 | 0.877 → 0.970 | 0.949 | 0.157 → 0.672 | 3 |
| other_phase | 355 | 0.865 → 0.961 | 0.897 | 0.118 → 0.549 | 21 |
| prior_not_outlined | 159 | 0.869 → 0.966 | 0.926 | 0.128 → 0.615 | 6 |
| prior_fragments_only | 12 | 0.794 → 0.926 | 0.842 | 0.045 → 0.402 | 2 |

Picture check by the data lead: the flagged pairs + 20 random main pairs.

**011a step 4 (2026-12-15): labels of the later scan's tumours** (`label_tumours.py`, rule D4; after the data lead's alignment grades: 7 of 52 pictures poor): main set 250 pairs, 1,235 tumours: **new 389** (< 10 mm 213, 10–19 136, 20–29 30, ≥ 30 10), already there 675, unsure 171 (132 within 10 mm of an earlier tumour without real overlap, 29 touching an earlier ignore region, 9 in poorly aligned pairs, 1 not covered). Test: 33 pairs, 65 new tumours in 12 pairs. Already-there tumours: volume ratio later / earlier median 0.98. Full table: `results/EXP-011a_labels_summary.md`. Step 5: 30 label pictures (training / validation pairs only) for the data lead's check before the rule is frozen.

**011b round 1 (2026-12-24): model A (later scan only) vs model B (+ aligned earlier scan)**; test opened once, pass marks from validation; full tables `results/EXP-011b_summary.md`, `EXP-011b_compare_*.md`.

| Test, 222 pairs, 744 new tumours (strict view) | A | B | B - A (95 % interval over patients) |
|---|---|---|---|
| **FROC mean, all new tumours (main measure)** | 0.331 | **0.654** | **+0.323 (+0.273 to +0.371)** |
| FROC mean, < 20 mm | 0.350 | 0.666 | +0.316 (+0.265 to +0.363) |
| New tumours found / missed (missed < 20 mm) | 385 / 359 (306) | 541 / 203 (177) | share found +0.210 (+0.143 to +0.276) |
| False alarms per pair (of them on already-there tumours) | 2.43 (320 of 539) | 0.80 (62 of 178) | -1.63 (-2.09 to -1.20) |
| "Any new tumour?" per pair, AUROC (188 pairs) | 0.811 | 0.910 | +0.100 (+0.027 to +0.175) |
| HCC pairs only (33 pairs, 65 new tumours), FROC mean | 0.363 | 0.530 | +0.167 (+0.095 to +0.352) |
| Other cancers (189 pairs), FROC mean | 0.322 | 0.666 | +0.344 (+0.295 to +0.395) |
| Lenient view (old tumours neutral), FROC mean | 0.488 | 0.713 | +0.225 (+0.176 to +0.268) |
| All tumours as targets: found at the pass mark | 1,541 of 1,760 | 1,525 of 1,760 | -0.009 (-0.023 to +0.004) |

| Test-only pairs | Pairs | A | B |
|---|---|---|---|
| Tumour appears (clean before): new tumours found | 73 | 124 of 355 (35 %) | 196 of 355 (55 %) |
| Tumour gone (clean now): false alarms per pair / pairs with one | 48 | 1.83 / 75 % | 1.23 / 65 % |
| Clean -> clean: false alarms per pair / pairs with one | 113 | 1.38 / 67 % | 1.02 / 52 % |

By the rule written before training the earlier scan **helps** (interval above 0). The first scoring job stopped at its own cross-check: the summary table left out 2 second detections of the same tumour (`FP_duplicate`) that the scorer counts; fixed, scorer numbers unchanged.

## 7. What we learned

The HCC main set alone is small (33 test pairs): EXP-011b needs the v2 pairs (≈ 1,300 more portal-venous pairs, mostly metastases) for training and a larger test set; HCC stays a separately reported subgroup.

011b: (1) The earlier scan roughly doubles the main measure. (2) It does not make the detector see more tumours overall (87 vs 88 % of all tumours found): it tells **new from old**; false alarms on old tumours fall from 320 to 62. (3) Holds for HCC and for other cancers; the HCC group is small (16 patients). (4) Weak spots of B: false alarms on 52 % of clean follow-ups, and only 55 % of the tumours that appear in a clean liver are found. Both models were trained only on pairs with tumours on both dates, so they have never seen a clean scan (likely reason, not tested). (5) Limits: one training per model, labels come from a rule on outlines drawn independently per date, one data source.

## 8. Next step

**EXP-012** (data lead, 2026-12-25): train B again with the clean scans added (the training pairs of the types appears / gone / clean), everything else unchanged, to reduce false alarms on clean follow-ups and to find more tumours that appear.

## 9. Files

- `make_pairs.py`: step 1 (pair list)
- `pair_pictures.py`, `pair_pictures.sh`: result pictures, both models side by side (every new tumour, every false alarm; pictures stay on the cluster, `outputs/experiments/EXP-011b/pictures/`)
- `results/EXP-011a_pairs_summary.md`: counts per set and split
- Big files stay on the cluster: `outputs/experiments/EXP-011a/` (pairs.csv with ids, later the aligned pairs)

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
