# All experiments at a glance

One line per experiment, in simple words. Exact numbers with intervals: `tracker.csv` and the card (`README.md`) and tables (`results/`) in each folder. All numbers come from the shared scorer (targets = cancers only, haemangiomas neutral).

**How to read the score:** FROC mean = share of tumours found, averaged over 1/8 to 8 false alarms per scan. 1.0 is perfect. "Small" = under 20 mm.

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
| EXP-009a | One model finds, another judges | 0.773 / 0.848 | 0.968 | not better than the 4-phase model alone |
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
| EXP-014 | Were new tumours already visible one scan earlier, and can they be found earlier? | part A done: **31 % of the new small tumours were already dark one scan earlier** (test; luck 5 %). In a blinded check 1 in 3 of these places looked like a tumour, no healthy place did: roughly 1 new small tumour in 10 could have been recognised about 100 days earlier. Too few to train on dark places (rule 2 not met). Part B: a judge that looks at the shape picks better places (step 1 passed: 7 of 11 picked places looked like a tumour, no healthy place was picked); 433 places of training patients picked; second blinded reading: 12 of 20 picked places looked like a tumour, 7 of 20 equally suspicious healthy places (rule met, thin evidence). The helper itself does not see new tumours early (5 of 286 at one mark per scan, model B 4 of 286); training not started, closing proposed |
| EXP-015 | Does it help to first expect the later scan and then compare (the idea of a world model)? | small go / no-go test on validation, ready to run |

## Where the files are

| What | Where (project storage, not in git) |
|---|---|
| Pictures of found and missed tumours and false alarms | `outputs/experiments/<EXP>/pictures/` (EXP-001 to 003, 005 to 009, 011b, 012, 013: development data) |
| Predicted masks, marks and scores | `outputs/experiments/<EXP>/` |
| Trained models | `checkpoints/<EXP>/` |
| Probability files | not kept: they can be made again from the models |
