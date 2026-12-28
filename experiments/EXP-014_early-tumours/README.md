# EXP-014: Early tumours (look-back): were new tumours already visible one scan earlier, and does the model mark them?

| Field | Value |
|---|---|
| ID | EXP-014 (part A = measurement, part B = training, only if part A's rules are met) |
| Owner | data-lead |
| Status | part A done (rule 1 met, rule 2 not met); part B started with the changed plan (section 8), step 1 <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-28 / – |
| Parent experiment | EXP-011 (model B, pairs, alignments, labels), EXP-012 (its open question) |
| Data | CancerVerse v1 + v2 batches 1–3: consecutive scans t1 → t2 with a stored, reliable alignment, validation and test patients: 797 pairs (240 / 557), 406 of them with model B's saved marks on t1 |
| Phases used | visibility: portal-venous on both dates; model B's marks: all phases |
| Split evaluated | validation and test, measured only. The test pairs' saved predictions are used a third time (data lead, 2026-12-28); nothing is chosen from them |

## 1. Question and hypothesis

EXP-012 left the question whether the tiny "false alarms" of model B are false. Patients come back, so the next scan can tell. First look (validation, half of the pairs, 2026-12-28): 8 % of the alarms became an outlined tumour at the next scan (luck 1 %), and 30 % of the new small tumours were already dark at the same place one scan earlier (healthy places: 5 %). If this holds, new tumours can be found one scan, about three months, earlier.

## 2. What changes compared with the parent

Part A: nothing is trained; saved marks and scans are looked at one scan earlier. Part B (later): model B trained again with "early" labels on the training patients' earlier scans.

## 3. Setup (part A)

| Step | What |
|---|---|
| Visibility | for each new tumour of t2 (rule D4): darkness of its place on the aligned t1 scan = (mean inside − median of the liver ring around it) / noise. "Dark" = darker than 95 % of the healthy places (same shape, no outline near them on either scan), so luck = 5 % |
| Marked early | model B's "new tumour" marks on t1 (made from t0 and t1 only) that touch no outline of t1, carried onto t2 with the stored alignment; does a new tumour lie within 3 mm? Luck: 30 random liver places per pair, carried the same way |
| Check of the carrying | t1's outlines carried by this code must equal the stored ones, otherwise the pair fails |
| Blinded picture check | 60 places on earlier scans of VALIDATION patients: 30 early places (at most 2 per patient) and 30 healthy places, as equally dark as possible, random order, no outline, key in another folder. Reader: the data lead (not a radiologist: a limit) |

## 4. How to run

```
qsub -t 1-50 experiments/EXP-014_early-tumours/measure.sh
qsub -hold_jid hope_e14_measure experiments/EXP-014_early-tumours/finish.sh      # summary + the 60 pictures
# after the reader has filled in reading/your_answers.csv (login node):
python -I experiments/EXP-014_early-tumours/reading.py result
```

## 5. Rules for part B (written 2026-12-28, before the measurement on the test pairs and before the reading)

| Rule | Measure | Needed |
|---|---|---|
| 1 | test patients: share of new tumours < 20 mm already dark one scan earlier | lower end of the 95 % interval (patients) above 10 % (luck 5 %) |
| 2 | blinded pictures: early places called "looks like a tumour" | at least 50 %, and at least 20 points more often than the healthy places |

| Result | Next |
|---|---|
| both met | part B: early labels for training patients, model B trained again; success = more new tumours found one scan earlier at the same number of false alarms |
| only rule 1 | the places are dark but do not look like tumours: report it, no training |
| rule 1 not met | early finding is not possible on these scans: closed |

Known limits: an early place can be dark for another reason (vessel, cyst); CancerVerse outlines each scan alone, so a tumour may simply have been overlooked at t1, which is exactly what this experiment looks for; only the next scan is used, a tumour can also be treated in between.

## 6. Results

**Part A, measurement (2026-12-28, 797 pairs, 0 failed; `results/EXP-014a_summary.md`):**

| Question | Validation | Test | Luck |
|---|---|---|---|
| New tumours < 20 mm already dark at the same place one scan earlier | 121 of 493 (25 %, 19 to 31) | **263 of 848 (31 %, 24 to 41)** | 5 % |
| New tumours model B had marked one scan early (its pass mark) | 4 of 319 (1 %, 0 to 3) | 27 of 599 (5 %, 2 to 7) | ≤ 2 % |
| Model B's alarms that become an outlined tumour at the next scan | 4 of 102 (4 %, 0 to 11) | 29 of 201 (14 %, 8 to 23) | 1 / 3 % |

Days between the two scans: median about 100. **Rule 1: met** (test, lower end 24 %, needed 10 %). The first look of the morning (30 %, validation) had only the pairs with tumours on both dates; with the "tumour appears" pairs it is 25 %.

**Blinded picture check (2026-12-28, one reader: the data lead, not a radiologist; `results/EXP-014a_reading.md`):**

| 60 places on earlier scans, equally dark | Called "looks like a tumour" | Something else | Nothing | Cannot tell |
|---|---|---|---|---|
| 30 where a tumour was outlined at the next scan | **10 (33 %)** | 14 | 5 | 1 |
| 30 healthy places | **0 (0 %)** | 17 | 12 | 1 |

Difference +33 points (95 % interval +14 to +53, over patients). **Rule 2: not met** (33 %, needed 50 %; the 20-point part is met). Darker limits do not raise the share (darker than −1.0 / −1.5 / −2.0 noise units: 40 / 33 / 33 %), so darkness alone cannot pick the true early tumours; shape does.

## 7. What we learned

(1) About three in ten new small tumours are already dark at that place one scan earlier (test 31 %, luck 5 %), about 100 days before. (2) About one in three of these places looks like a tumour to a blinded reader, no healthy place does: roughly one new small tumour in ten was recognisable one scan earlier (0.31 × 0.33; validation 0.25 × 0.33 = 8 %). (3) Model B marks about 5 % of the new tumours early. (4) Dark places are not good enough as training labels: two thirds would be wrong. Limits: one reader, 30 places, validation patients.

## 8. Next step

By the rule: report it, **no training on these labels**. The data lead wants part B; proposed way that respects the finding (to be decided, it is a changed design and must be written here before it starts): pick early places by shape, with EXP-013's judge network applied to the EARLIER scan, instead of by darkness; check it against the 60 answers; then a second blinded reading of about 40 newly picked places of TRAINING patients; train only if at least 50 % of them are called tumour and at least 20 points more than the healthy places.

Correction (2026-12-28): the existing judge must not score the training patients. The earlier scan of 673 of its 1,177 training pairs (57 %) was also a later scan in its own training, where an early tumour without an outline counted as "nothing". So the judge is first trained again in five patient groups, each time without the patients it scores. 

**Decision (data lead, 2026-12-28): the changed plan, step by step (option A).** Steps and stop rules:

| Step | What | Stop when |
|---|---|---|
| 1 | EXP-013's judges score the 60 places already read | rule below not met |
| 2 | judges that have never seen the training patients (five patient groups) | – |
| 3 | pick places of new tumours < 20 mm of TRAINING patients on the earlier scan, score above the limit of step 1 | fewer than about 100 places |
| 4 | second blinded reading of about 40 pictures: half picked places, half healthy places with equally high scores | < 50 % of the early places called tumour, or < 20 points above the healthy places |
| 5 | model B trained again with the picked places as new tumours | success: more new tumours found one scan early at the same number of false alarms, main strict FROC mean falls by no more than 0.05 |

Rule of step 1, written before any of the 60 places was scored: main score = 1 − P(nothing) of paper B's judge (`B_noown`), highest of 7 positions around the place. Most places have no aligned scan before the earlier one (37 of 60 have), so every place is shown the same scan twice. **Met when the AUROC of the 10 places called "tumour" against the other 50 has the lower end of its 95 % interval (patients) above 0.5.** Second score, shown next to it: paper A's five judges, which look at one scan and have never seen a CancerVerse patient; if they meet the same rule and are not clearly worse (AUROC at most 0.05 lower), they do the picking and step 2 is not needed. Limit for picking: the lowest score at which at least 60 % of the early places above it were called tumour (at least 6 places). The 60 places decide only how to pick; the independent test is step 4.

## 9. Files

- `measure.py/.sh` (one row per tumour, healthy place and mark), `summarise_014.py` (page with intervals), `reading.py` (blinded pictures and their result), `finish.sh`
- Big files stay on the cluster: `outputs/experiments/EXP-014/` (`measure/`, `reading/`, `reading_key/`, `reading_solution/`)

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
