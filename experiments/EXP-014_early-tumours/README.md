# EXP-014: Early tumours (look-back): were new tumours already visible one scan earlier, and does the model mark them?

| Field | Value |
|---|---|
| ID | EXP-014 (part A = measurement, part B = training, only if part A's rules are met) |
| Owner | data-lead |
| Status | **closed 2026-12-29** (finding kept, no training) <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-28 / 2026-12-29 |
| Parent experiment | EXP-011 (model B, pairs, alignments, labels), EXP-012 (its open question) |
| Data | CancerVerse v1 + v2 batches 1–3: consecutive scans t1 → t2 with a stored, reliable alignment, validation and test patients: 797 pairs (240 / 557), 406 of them with model B's saved marks on t1 |
| Phases used | visibility: portal-venous on both dates; model B's marks: all phases |
| Split evaluated | validation and test, measured only. The test pairs' saved predictions are used a third time (data lead, 2026-12-28); nothing is chosen from them |

## In short (final, 2026-12-29)

**"The early look": was a new tumour already visible one scan earlier, and can we find it there?** For every new tumour we looked at the same place on the scan before (median about 100 days earlier).

| Question | Answer | Patients |
|---|---|---|
| Was the place already dark? | **31 % of the new tumours < 20 mm** (24 to 41; luck 5 %) | test, 848 tumours |
| Did a dark place look like a tumour to a blinded reader? | 10 of 30; 0 of 30 equally dark healthy places | validation |
| So how many could have been recognised? | roughly 1 in 10 (0.31 × 0.33) | estimate |
| Does model B mark them early? | 5 % (27 of 599, all sizes) | test |
| Does the helper (EXP-013) mark them early? | no: 5 of 286, model B alone 4 of 286, at one mark per scan | validation |
| Can a judge pick early places by shape? | better than by darkness: 12 of 20 looked like a tumour, but also 7 of 20 equally suspicious healthy places (+25 points, −6 to +54) | training, second reading |

**Conclusion:** many new tumours leave a trace one scan earlier, and about one in ten could be recognised there, but none of our methods finds them when it has to search the whole liver. We report this as a finding; no model was trained.

**What we learned**

1. **Knowing where to look is not the same as finding.** At the known place the judge gave 13 % of all new small tumours a high score one scan early (healthy places 1.3 %); searching the whole liver, too many other spots score as high.
2. **Shape tells more than darkness** (60 % against 33 % called tumour), but a third of the most suspicious healthy places also look like tumours. Some may be tumours nobody outlined (not tested).
3. **Good early examples are rare:** 433 places picked, only 134 to 238 usable for model B, about 60 % of them right. Too few to train a detector.
4. **A judge must never score scans it was trained on:** 57 % of the earlier scans had been in its training as later scans, where an early tumour without an outline counts as "nothing". Five judges, each without one fifth of the patients, solved this.
5. **Rules written before each step kept us honest:** rule 2 of part A stopped a training in which two of three labels would have been wrong.

**What we may say:** 31 % of the new small tumours were already dark one scan earlier. **What we may not say:** that they were visible tumours, or that our method finds them early. **Limits:** one reader who is not a radiologist, 60 + 40 pictures, one data source, portal-venous scans, a dark place can have other causes.

**What the risk map (EXP-017) can reuse:** the look-back measurements of all splits (`measure/`, `measure_train/`), the 433 picked places with their scores (`partB/picked.csv`), the five fair judges (`checkpoints/EXP-014/judges/`), both readings with their answers, and the comparison at equal numbers of marks (`helper_early.py`). Lesson for its design: judge it by searching the whole liver, never at known places.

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

**Step 1 result (2026-12-28): rule met by the main score** (`results/EXP-014b_step1.md`).

| Score | "Tumour" places (10) against the other 50, AUROC | Rule |
|---|---|---|
| Judge of paper B, same scan shown twice | **0.84 (0.62 to 0.98)** | met |
| Five judges of paper A | 0.51 (0.29 to 0.72) | not met |
| Darkness only | 0.61 (0.44 to 0.78) | – |

Limit for picking: 0.4087. Above it lie 11 of the 30 early places, 7 of them called tumour (64 %), and none of the 30 healthy places. The 64 % is optimistic, because the limit was chosen on the same places. Check that showing the same scan twice works: on later scans of 10 validation pairs the judge separates 20 outlined tumours < 20 mm from 60 other dark spots with AUROC 0.98 (one judge of paper A: 0.70). Paper A's judges fail, so step 2 is needed.

**Steps 2 and 3 (2026-12-28, jobs 8133994, 8133997, 8134001, all exit 0).** Five judges trained, each without one fifth of the training patients. On the 60 places of the first reading they rank as well as the first judge (AUROC 0.79 to 0.88); above the limit lie 9 to 12 early places per judge, together 27 of 52 called tumour (52 %), and 1 of 150 healthy ones. So step 4 is expected to be close to the needed 50 %. Training patients: 3,255 new tumours < 20 mm measured, 1,010 (31 %, luck 5 %) already dark one scan earlier, **433 of them picked by shape (141 patients; needed: about 100)**; of 22,085 healthy places 290 (1.3 %) score as high. Step 4: 40 pictures made (20 early, 20 healthy with equal scores, median 0.91 in both groups).

**Step 4 result (2026-12-29, one reader: the data lead; `results/EXP-014b_reading.md`): rule met.**

| 40 places on earlier scans of training patients | Looks like a tumour | Something else | Nothing |
|---|---|---|---|
| 20 early places picked by shape | **12 (60 %, 39 to 78)** | 7 | 1 |
| 20 healthy places, equally suspicious for the judge | 7 (35 %) | 2 | 11 |

Needed: at least 50 % and at least 20 points more than the healthy places; reached: 60 % and +25 points. **The evidence is thin:** the interval of the difference is −6 to +54 points (over patients; the rule did not ask for more). Picking by shape works better than darkness (33 % in part A). A third of the most suspicious healthy places also looked like a tumour; some may be tumours nobody outlined (not tested), and such places are rare (1.3 % of the healthy places).

What step 5 would have to work with: 238 of the 433 picked places lie on scans that have a scan before them in the training pairs, 134 of them (64 scans, 46 patients) in model B's own 733 pairs. With about 60 % right labels that is roughly 80 to 140 correct new examples next to 3,293 small new tumours: a small gain at best. Proposed before any training: measure on validation patients how many new tumours model B + the judge of EXP-013 already marks one scan early (saved marks, no training); it is also the baseline step 5 has to beat. **Decided by the data lead (2026-12-29): check first.**

**Check before step 5: does model B + helper already see new tumours one scan early? (rule written 2026-12-29, before the measurement)** Validation pairs only (119 pairs whose earlier scan was scored, 30 patients, 319 new tumours, 286 of them < 20 mm); saved marks, no training. A new tumour counts as seen early when a mark on the earlier scan that touches no outline there lies within 3 mm of it. Both methods are compared at the same number of such marks per scan. Main measure: share of the new tumours < 20 mm seen early at 1 mark per scan.

| Result | Reading | Next |
|---|---|---|
| helper at least 4 points above luck (= half of the about 8 % a reader could recognise on validation scans: 25 % dark × 33 %) **and** interval of helper − model B above 0 (patients) | the helper is the early detector | **no training**; confirmation once on the test pairs, then EXP-014 is finished |
| otherwise | the helper does not see them early enough | step 5 (training) is the only way left; the data lead decides, knowing that only 134 to 238 examples are usable |

**Result (2026-12-29, job 8144779, 119 pairs, 0 failed; `results/EXP-014b_helper_early.md`): rule not met.**

| Marks per earlier scan | Luck | Model B alone | Model B + helper | Difference (95 %, patients) |
|---|---|---|---|---|
| **1 (main)** | 0.6 % | 4 of 286 (1.4 %) | 5 of 286 (1.7 %) | +0.3 points (−1.6 to +2.4) |
| 2 | 1.1 % | 11 (3.8 %) | 17 (5.9 %) | +2.1 points (−0.8 to +5.1) |

Reading: when we point the judge at the right place, it finds many early places suspicious (section 8, step 3), but when it has to search the whole liver, other spots look just as suspicious. Early finding is not solved by the helper. No training with 134 to 238 examples: EXP-014 is closed as a finding (data lead, 2026-12-29); the question goes into the risk map (EXP-017), which predicts from the earlier scan.

Commands for steps 2 to 4 (the limit is fixed in `pick_places.sh`; the job makes no pictures when fewer than 100 places are picked):

```
qsub -t 1-5 experiments/EXP-014_early-tumours/judge_folds.sh
qsub -N hope_e14_mtrain -t 1-20 experiments/EXP-014_early-tumours/measure.sh --train
qsub -hold_jid hope_e14_judges,hope_e14_mtrain experiments/EXP-014_early-tumours/pick_places.sh
# after the reader has filled in partB/reading/your_answers.csv:
python -I experiments/EXP-014_early-tumours/reading.py result --out <HOPE_ROOT>/outputs/experiments/EXP-014/partB
```

## 9. Files

- Part B: `judge_places.py` (scores places by shape), `step1_result.py`, `judge_folds.sh` (step 2), `measure.sh --train` + `pick_places.py/.sh` (steps 3 and 4)
- `measure.py/.sh` (one row per tumour, healthy place and mark), `summarise_014.py` (page with intervals), `reading.py` (blinded pictures and their result), `finish.sh`
- Big files stay on the cluster: `outputs/experiments/EXP-014/` (`measure/`, `reading/`, `reading_key/`, `reading_solution/`)

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
