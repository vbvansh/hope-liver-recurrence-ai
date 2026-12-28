# EXP-014: Early tumours (look-back): were new tumours already visible one scan earlier, and does the model mark them?

| Field | Value |
|---|---|
| ID | EXP-014 (part A = measurement, part B = training, only if part A's rules are met) |
| Owner | data-lead |
| Status | running: part A (code tested 2026-12-28) <!-- planned / running / done / failed / abandoned --> |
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

–

## 7. What we learned

–

## 8. Next step

–

## 9. Files

- `measure.py/.sh` (one row per tumour, healthy place and mark), `summarise_014.py` (page with intervals), `reading.py` (blinded pictures and their result), `finish.sh`
- Big files stay on the cluster: `outputs/experiments/EXP-014/` (`measure/`, `reading/`, `reading_key/`, `reading_solution/`)

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
