# EXP-016a: EXP-016 specialised on the treated patients: is the cancer back?

| Field | Value |
|---|---|
| ID | EXP-016a (track 2) |
| Owner | data-lead (idea: 2026-12-31) |
| Status | **running** (smoke test 8157231 passed; 8157232: A, C and EXP-016 done, B training) <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-31 / – |
| Parent experiment | EXP-016 |
| Data | CancerVerse. **Treated patients** = liver cancer before + last scan clean. Two groups: a new tumour today (cancer came back, "yes") and still clean today ("no"). Every contrast phase; pairs with a scan without dye or an unreliable alignment are left out |
| Split evaluated | validation for choices (pass mark), then all test pairs of the treated patients |

## 1. Question

EXP-016 learned from all patients. Does it get better at recurrence when it specialises on the treated patients?

## 2. What changes

| Way | First training | Second training |
|---|---|---|
| A | EXP-016 (all patients) | goes on with all training patients, 15,000 steps |
| B | practice only (no tumour labels) | only the treated patients, 40,000 steps |
| **C** | EXP-016 (all patients) | only the treated patients, 15,000 steps |

A and C start from the same network and take the same number of steps; the only difference is WHO the second training sees. In all three ways, different from EXP-016: (1) an own yes / no answer; (2) 45 % of the crops come from scan pairs without any new tumour (against false alarms on clean livers); (3) the extra pairs of the other contrast phases. Everything else as in EXP-016.

## 3. Patients

| Scan pairs (patients) | Training | Validation | Test |
|---|---|---|---|
| Came back | 153 (115), 655 new tumours | 18 (16), 86 | 34 (29), 138 |
| Did not come back | 248 (93) | 21 (15) | 67 (28) |

**160 patients with a recurrence (before: 97).** Of the 328 extra pairs 245 are used; left out: 34 with a scan without dye, 34 with an unreliable alignment, 4 without any, 11 without a clearly new tumour (`cohort.py`, job 8157226).

## 4. How to run

```
qsub -N hope_extra_label experiments/EXP-011_longitudinal-new-tumours/extra.sh label
qsub -N hope_coh_maps  -hold_jid hope_extra_label -t 1-8 experiments/EXP-016a_treated-patients/cohort.sh maps
qsub -N hope_coh_build -hold_jid hope_coh_maps          experiments/EXP-016a_treated-patients/cohort.sh build
qsub -N hope_16a_smoke -hold_jid hope_coh_build         experiments/EXP-016a_treated-patients/run.sh smoke
qsub -N hope_16a       -hold_jid hope_16a_smoke -t 1-4  experiments/EXP-016a_treated-patients/run.sh train
qsub -N hope_16a_eval  -hold_jid hope_16a               experiments/EXP-016a_treated-patients/evaluate.sh
```
Every step refuses to start when the one before has not finished well (READY, smoke test marker).

## 5. Evaluation (written 2026-12-31, before any training)

Shared scorer 1.4, strict view, IoU ≥ 0.1, one-to-one; bootstrap over patients. All pairs of the treated patients, yes and no together, so false alarms on clean livers count. EXP-016 is scored again on exactly the same pairs.

| Question | Measure on the test set | Yes when |
|---|---|---|
| **1 (main). Is way C better than EXP-016?** | FROC mean; AUROC of "is it back?" | 95 % interval above 0, each reported separately |
| 2. Is it the specialisation, or only more training? | C − A, the same measures | interval above 0 |
| 3. Is the first training on all patients needed? | C − B | interval above 0 |
| 4. Does the own yes / no answer help? | AUROC of way C, own answer against the strongest point | interval above 0 |

Always shown: false alarms on clean pairs, local / elsewhere, old pairs (portal-venous) and extra pairs separately, validation next to the test.
**Known limit, written down before:** with about 34 test patients only differences of about 0.10 can be proven. If C is better on validation and test but not proven, five-fold decides later, for the final version.

| Result | Next |
|---|---|
| still false alarms at the treated place | EXP-018: scar or cancer? |
| still false alarms elsewhere | EXP-019: all earlier scans |
| known patients much better than unseen ones | planted recurrences, or EXP-020 |

## 6. Results

–

## 7. What we learned

–

## 8. Tests before the first run (2026-12-31)

The extended network gives exactly EXP-016's marks and outlines before the second training (largest difference 0.0); every weight gets a gradient; the centres of new tumours stay on the tumours after flipping, turning and resizing (73 of 73); mix of the crops for the treated patients: 35 % with a new tumour, 65 % clean; label step tested on every type of extra pair (14 pairs; the first label job 8157193 had stopped on a type the test had not covered); memory maps, patient lists and training files made for 14 / 9 extra pairs; miniature run on the processor: training, continuing after a stop, prediction and scoring of one pair; the evaluation runs on old and extra pairs together (17 pairs). Not tested before: the GPU (that is the smoke test).

## 9. Files

- `cohort.py`, `cohort.sh`: the treated patients, their memory maps and training files
- `train016a.py`, `run.sh`: the three ways, prediction; `evaluate.sh`: the common evaluation
- uses `../EXP-016_searcher/` (network, crops, losses, evaluation) and `../EXP-011_longitudinal-new-tumours/extra_recurrence_pairs.py`

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
