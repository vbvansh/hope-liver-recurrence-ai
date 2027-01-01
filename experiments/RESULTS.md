# All experiments at a glance

One line per experiment, in simple words. Exact numbers with intervals: `tracker.csv` and the card (`README.md`) and tables (`results/`) in each folder. All numbers come from the shared scorer (targets = cancers only, haemangiomas neutral).

**How to read the score:** FROC mean = share of tumours found, averaged over 1/8 to 8 false alarms per scan. 1.0 is perfect. "Small" = under 20 mm.

**Names:** nnU-Net = the standard network; model A = nnU-Net on the later scan, model B = nnU-Net on both scans; judge = our own small network of EXP-013 (not nnU-Net) that says "tumour or not" for one spot; finder = marks dark spots, no training; helper = finder + judge.

**Since 30 Dec 2026 every new experiment is about RECURRENCE: a patient treated for liver cancer before gets cancer again (at the original place or elsewhere in the liver).** EXP-011 to EXP-015 measured new tumours in general (only 15 % of them belong to recurrence patients) on CancerVerse batches 1 to 3 (round 1); from EXP-016 on all five batches (round 2).

## One visit (paper A), test set of 170 patients, 257 tumours, 78 of them small

| ID | Question | Test: small / all | Patients with vs without cancer (AUROC) | Answer |
|---|---|---|---|---|
| EXP-001 | How good is a tuned nnU-Net (ResEnc M, 4 phases)? | 0.740 / 0.853 | 0.968 | baseline |
| EXP-002 | Is a bigger network better? | 0.630 / 0.824 | 0.991 | no, worse on small tumours |
| EXP-003 | How good is the classic nnU-Net? | 0.630 / 0.803 | 0.962 | clearly below EXP-001 |
| EXP-004 | Which differences are real, and what is missed? | – | – | M beats the others on small tumours; misses are small and faint |
| EXP-005 | Is one phase (portal-venous) enough? | 0.782 / 0.848 | 0.933 | yes for finding tumours, worse for judging patients |
| EXP-006 | Does extra practice on small tumours help? | 0.707 / 0.844 | 0.980 | no |
| **EXP-007a** | The baseline, trained 5 times (4 phases) | **0.760 / 0.869** | 0.973 | **reference for paper A** |
| EXP-008b | Does training with CancerVerse scans help? | 0.696 / 0.790 | 0.906 | better on CancerVerse (all tumours 0.325 → 0.551), worse on our own data |
| EXP-009a | One nnU-Net finds, a second nnU-Net scores (the only place where an nnU-Net was called "judge") | 0.773 / 0.848 | 0.968 | not better than the 4-phase model alone |
| EXP-010 | Fair comparison with the teammate's method | – | – | on hold |

## Follow-up scans (paper B), test: 222 scan pairs, 744 new tumours, 674 of them small

| ID | Question | Test: small / all | "Any new tumour?" (AUROC per pair) | Answer |
|---|---|---|---|---|
| EXP-011b, model A | New tumours from the later scan only | 0.350 / 0.331 | 0.811 | cannot tell new from old |
| **EXP-011b, model B** | Does the earlier scan help? | **0.666 / 0.654** | 0.910 | **yes, clearly** (reference until 29 Dec 2026). Weak: a false alarm in 52 % of the clean follow-ups |
| EXP-012 | Do clean scans in the training cure these false alarms? | 0.629 / 0.617 | 0.912 | no. At equal numbers of found tumours the alarms on clean livers stay the same (52 vs 51 %) |
| **EXP-013, model B + helper** | Does a second reader (finder + judge) make model B better? | **0.749 / 0.732** | 0.910 (unchanged by design) | **yes: best method for paper B since 29 Dec 2026.** False alarm in 37 % of the clean follow-ups |

## Both papers and new directions

| ID | Question | State |
|---|---|---|
| **EXP-013** | Does a detector that is not nnU-Net (blob finder + small judge network) add tumours nnU-Net overlooks? | **yes, on development data.** Small tumours: paper A 0.693 → 0.752, paper B 0.612 → 0.693. But comparing with the patient's own liver is not the reason: without it the result is the same. **Test (opened once, 28 Dec): paper B confirmed, 0.666 → 0.749 (+0.083, +0.056 to +0.112), clean follow-ups with a false alarm 52 → 37 %; paper A not confirmed, 0.799 → 0.815 (+0.017, −0.017 to +0.044)** |
| EXP-014 | "The early look": were new tumours already visible one scan earlier, and can they be found there? | **closed 29 Dec 2026, a finding, no training.** 31 % of the new small tumours were already dark one scan earlier (test; luck 5 %), about 1 in 10 could have been recognised (blinded reading). But neither model B (5 %) nor the helper finds them when searching the whole liver, and good examples are too few to train on. The question goes on in the risk map (EXP-017) |
| EXP-015 | "Expect, then compare": does it help to first guess the later scan and then look for surprises (the idea of a world model)? | **no** (validation, 30 Dec 2026). A new tumour is a surprise (0.94), but the trained judge already knows it (0.99): with surprise 0.691, with plain difference 0.691. Useful by-products: the helper is stable over six more trainings (0.684 to 0.698), and most missed small tumours are lost in the search, not in the judging |
| **EXP-016** (track 2) | "Is it back?": can our own network, which knows where the original cancer was (memory map), find recurrences? | **running; first results 31 Dec 2026 (one training):** patients with liver cancer before and a clean last scan (test): FROC mean 0.548, 77 of 110 returning tumours found; wider group 0.627; "is it back?" AUROC 0.787. Weak: false alarms on clean livers (54 of 73 pairs); own yes / no answer is next |
| **EXP-016a** (track 2) | Does EXP-016 get better at recurrence when it specialises on the treated patients (came back / did not come back)? Three ways: all patients, only treated patients, first all then treated | running (1 Jan 2027); 160 patients with a recurrence instead of 97 |
| **EXP-017** (track 2) | "Where will it come back?": can a risk map on the clean scan after treatment beat the simple rule "near the original place"? | **first run 31 Dec 2026: yes on training + validation patients** (five-fold, 68 patients: AUROC 0.844 against 0.758, +0.086, +0.044 to +0.130); test (14 patients) 0.813 against 0.718 (+0.095, −0.007 to +0.206). Open before any claim: the same with the last scan in its original shape |
| **EXP-017a** (track 2) | Does the gain of the risk map stay when the clean scan is read in its original shape, with more patients? | **yes (31 Dec 2026):** AUROC 0.850 against 0.751 for the simple rule (99 training + validation patients, five-fold: +0.100, +0.063 to +0.136); test 0.833 against 0.782 (22 patients: +0.051, −0.032 to +0.128, not proven) |
| Track 1: comparison and ablation | Is EXP-016 better than the published methods, and which of its parts does the work? Card: `TRACK-1_comparison-and-ablation/` | **comparison, first result (one training each), final definition of recurrence** (liver cancer before, last scan clean, new tumour today; test 56 pairs): FROC mean EXP-016 0.548, nnU-Net 0.357, nnU-Net with our memory map 0.400; both differences proven on test and validation. In the wider group used before, nnU-Net with the map is as good on the test set (0.643 against 0.627). Difference Weighting is training. **Ablation:** at the end; first sign: without the memory map 0.577, so the map gives no gain yet (more found, more false alarms) |
| Track 3: small tests | Does the memory map also help nnU-Net? Card: `TRACK-3_small-tests/` | **yes for finding recurrences:** 0.437 → 0.643 on the test set (+0.206, +0.088 to +0.347); no for "is it back?" (AUROC 0.674 → 0.537) and more false alarms on clean livers (48 → 67 of 73 pairs) |

## Where the files are

| What | Where (project storage, not in git) |
|---|---|
| Pictures of found and missed tumours and false alarms | `outputs/experiments/<EXP>/pictures/` (EXP-001 to 003, 005 to 009, 011b, 012, 013: development data) |
| Predicted masks, marks and scores | `outputs/experiments/<EXP>/` |
| Trained models | `checkpoints/<EXP>/` |
| Probability files | not kept: they can be made again from the models |
