# EXP-013: Own-liver comparison: a spot finder and a small network that compares each spot with the same patient's own liver (and the earlier scan)

| Field | Value |
|---|---|
| ID | EXP-013 |
| Owner | data-lead |
| Status | **closed 2026-12-29**; test opened once, 2026-12-28: paper B confirmed, paper A not confirmed <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-25 / 2026-12-28 |
| Parent experiment | EXP-007 (paper A partner), EXP-011 / EXP-012 (paper B partner) |
| Data | Paper A: release v1.1, 673 training + validation patients. Paper B: CancerVerse follow-up pairs of EXP-011b + the clean pairs of EXP-012 |
| Phases used | portal-venous |
| Split evaluated | sections 1 to 7: development data only (A five-fold cross-validation, EXP-007's patient groups; B validation pairs). Section 8: the test patients, opened once with everything fixed before |
| Code commit | see git log of this folder |

## In short (final, 2026-12-29)

**"The helper": a second reader for nnU-Net.** nnU-Net misses many small tumours. A finder without training marks dark spots in the liver, a small network (the judge) decides "tumour or not", and its opinion is combined with nnU-Net's marks.

| Test patients (opened once) | nnU-Net alone | With the helper | Difference (95 % interval) | Conclusion |
|---|---|---|---|---|
| **Two scans (paper B)**, 222 pairs: FROC mean, new tumours < 20 mm | 0.666 | **0.749** | +0.083 (+0.056 to +0.112) | **it works** |
| new tumours found, of 744 | 541 | 564 | +3.1 points (+1.1 to +5.0) | |
| clean follow-ups with a false alarm, of 113 | 59 (52 %) | 42 (37 %) | −15 points (−25 to −7) | |
| **One scan (paper A)**, 170 patients: FROC mean, tumours < 20 mm | 0.799 | 0.815 | +0.017 (−0.017 to +0.044) | **not proven** |

What we may say: a second, independent judge makes the detection of new tumours on follow-up scans better, mainly by sorting nnU-Net's marks, and lowers the false alarms on clean livers. What we may not say: that comparing with the patient's own liver is the reason (the same network without it is as good), that the helper finds what nnU-Net never marks on follow-ups (0 of 100 at one false alarm per pair), or that it helps on single scans. Limit: one training of the follow-up judge; a second one is advisable before the paper is written.

## 1. Question and hypothesis

nnU-Net never marks 21–25 % of the small tumours (< 20 mm), although 77–91 % of those can be told from healthy liver on the scan itself, and other phases or the earlier scan do not make them more visible (validation, 25 Dec 2026). So the search fails, not the image. Does a detector that is **not** nnU-Net add tumours nnU-Net overlooks: a finder without training proposes dark spots, and a small network compares each spot with healthy pieces of **the same patient's liver** (the patient is their own control) and, on follow-ups, with the same place in the earlier scan? One method for one-visit scans (paper A) and follow-ups (paper B).

## 2. What changes compared with the parent

A new detector next to nnU-Net; nnU-Net itself is not changed. The control runs differ from the main runs in one thing only: the own-liver references are left out.

## 3. Setup

| Part | Value |
|---|---|
| Finder (`spots.py`) | dark blobs (Laplacian of Gaussian, σ 2 / 3 / 4.5 / 6.5 mm) in the automatic liver, ≥ 3 mm from its edge, strongest 400 per scan; no training, no tumour mask. Settings chosen on 32 training pairs of EXP-011b (reached there: 89 % of new tumours < 10 mm and 87 % of 10–19 mm with 300 spots), then fixed for both papers |
| Healthy references | 32 random places deep in the same liver with ordinary brightness and no blob; from the scan and the automatic liver only. In a test on 48 cases 0.5–7 % of them lay on a tumour; the network sees 8 (training) or 16 (scoring) at once |
| Judge (`judge.py`) | 2.5 M parameters: a shared 3D encoder (cube of 32 mm at 1 mm + 64 mm at 2 mm), attention over the spot and its references, last layer sees spot − own liver and spot − earlier scan. HU / 100 for every patient, so the patient's own level is known through the references only. Answers: nothing / tumour (B: new / already there) / inside a large tumour (its spots are too small to count as hits; nnU-Net finds large tumours) |
| Training | 12,000 steps of 16 scans × 10 spots, AdamW, one seed; no choice on held-out data |
| Joining (`join.py`) | nnU-Net's marks + the judge's spots on unmarked places (spot centre outside every mark, IoU with a mark < 0.1; touching spots become one mark), one common score by logistic regression, cross-fitted over five patient groups. Checked with made-up judges on real cases: a perfect judge gains, a random one adds nothing |
| Runs | A: 5 patient groups × {with, without own liver}; B: {with, without own liver}, the earlier scan always included |

## 4. How to run

```
qsub -t 1-20 experiments/EXP-013_own-liver-comparison/make_spots.sh A
qsub -t 1-40 -hold_jid hope_prep012 experiments/EXP-013_own-liver-comparison/make_spots.sh B
qsub -N hope_e13_smoke -hold_jid hope_e13_spots experiments/EXP-013_own-liver-comparison/judge.sh smoke
qsub -t 1-12 -hold_jid hope_e13_smoke experiments/EXP-013_own-liver-comparison/judge.sh
for v in A_007b A_007a B_011b B_clean B_012; do qsub -hold_jid hope_e13_judge experiments/EXP-013_own-liver-comparison/evaluate.sh $v; done
```

Test check (section 8), in two stages:

```
# stage 0, development data only, done 2026-12-28: regression + pass marks + checksums of the judges -> results/EXP-013_test_frozen_*.json
bash experiments/EXP-013_own-liver-comparison/freeze_test.sh
# stage 1, blind: spots and judge scores of the test scans, no tumour map is opened
qsub -N hope_e13_tspots -t 1-5 experiments/EXP-013_own-liver-comparison/make_spots.sh A_test
qsub -N hope_e13_tspots -t 1-20 experiments/EXP-013_own-liver-comparison/make_spots.sh B_test
qsub -hold_jid hope_e13_tspots experiments/EXP-013_own-liver-comparison/judge_test.sh
# stage 2, opens the test once (after stage 1 has been checked)
qsub experiments/EXP-013_own-liver-comparison/evaluate_test.sh
qsub -hold_jid hope_e13_teval experiments/EXP-013_own-liver-comparison/pictures_test.sh
```

## 5. Evaluation (written 2026-12-25, before any training)

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 14 Dec 2026)** | A: malignant only (haemangioma neutral). B: new tumours, strict view (a mark on an already-there tumour is a false alarm) |
| Evaluation code | `evaluation/scorer.py` 1.4, `evaluation/compare.py` (2,000 resamples over patients) |
| Lesion matching rule (fixed) | IoU ≥ 0.1, one-to-one; a spot is drawn as a ball of 1.25 × the blob's radius |
| Main measure | FROC mean of targets < 20 mm, development data |

Decision rule, for each paper separately (A: view A_007b; B: view B_011b):

| Question | Compared | Yes when |
|---|---|---|
| 1. Does the method add to nnU-Net? | nnU-Net + judge − nnU-Net alone | interval above 0 |
| 2. Is the own-liver comparison the reason (the claim)? | with − without own-liver references | interval above 0 |
| 3. Is it the new spots, not only better ranking? | nnU-Net + judge − nnU-Net's marks re-scored | interval above 0 |

| Result | Reading | Next |
|---|---|---|
| 1 and 2 yes | the patient as their own control finds tumours nnU-Net overlooks: the new idea for that paper | second seed, then the test sets once with everything fixed; comparison with the teammate's detector (paper A) |
| 1 yes, 2 no | the finder + judge help, but "own liver" cannot be claimed | keep as a tool, look for the reason |
| more found, but not at equal false alarms | the judge is too weak | improve the judge once (more data, joint training of A and B) or stop |
| 1 no | direction closed | write it down |

Always reported: how many of nnU-Net's never-marked small tumours are found at the same number of false alarms; the reference baseline with 4 phases (view A_007a); the views with the 60 clean validation pairs, partner model B (B_clean) and partner EXP-012 (B_012). Known limits: dark spots only; the finder settings and the ball size were chosen on development cases; the common score's regression is cross-fitted on the development data.

## 6. Results

Development data only (A: 673 patients cross-validated; B: 138 validation pairs). nnU-Net alone reproduces its known values (A 0.6926, B 0.6115). Full pages: `results/EXP-013_<view>.md`.

| FROC mean, targets < 20 mm | nnU-Net alone | + judge with own liver | + judge without own liver |
|---|---|---|---|
| Paper A, portal-venous nnU-Net (A_007b, main) | 0.693 | **0.752** | 0.757 |
| Paper A, 4-phase reference baseline (A_007a) | 0.717 | 0.750 | 0.751 |
| Paper B, model B (B_011b, main) | 0.612 | **0.693** | 0.693 |
| Paper B with 60 clean pairs, model B (B_clean) | 0.523 | 0.575 | 0.569 |
| Paper B with 60 clean pairs, EXP-012 (B_012) | 0.505 | 0.555 | 0.550 |

| Question (rule of 25 Dec) | Paper A | Paper B |
|---|---|---|
| 1. Does it add to nnU-Net? | **yes**: +0.060 (+0.027 to +0.097); 4 phases +0.033 (+0.016 to +0.059) | **yes**: +0.082 (+0.051 to +0.101) |
| 2. Is the own-liver comparison the reason? | **no**: −0.004 (−0.017 to +0.010) | **no**: +0.001 (−0.020 to +0.011) |
| 3. Is it the new spots? | **yes**: +0.059 (+0.031 to +0.092) | yes, but small: +0.009 (+0.002 to +0.021); re-scoring model B's own marks alone gives +0.073 |

| Small tumours found at the same number of false alarms | nnU-Net alone | + judge |
|---|---|---|
| Paper A, 263 tumours: 0.5 / 1 / 2 per scan | 189 / 193 / 198 | 197 / 213 / 219 |
| ... of the 65 nnU-Net never marks | 0 / 0 / 0 | 15 / 21 / 25 |
| Paper B, 360 new tumours: 0.5 / 1 / 2 per pair | 212 / 253 / 272 | 247 / 266 / 277 |
| ... of the 76 model B never marks | 0 / 0 / 0 | 0 / 0 / 4 |

At nnU-Net's own strict pass mark in paper A (0.17 false alarms per scan) nothing is gained (151 vs 151). Pictures: `outputs/experiments/EXP-013/pictures/` (paperA_never_marked: 21 now found, 44 still missed, 60 new false alarms; paperB_validation).

## 7. What we learned (from the development data; the test result is in section 8)

(1) A second, independent detector adds small tumours that nnU-Net overlooks (paper A: a third of the never-marked ones at one false alarm per scan), and it sorts model B's marks better (paper B). (2) **The own-liver comparison is not the reason**: the same network without the healthy pieces is just as good, so "the patient is their own control" cannot be claimed. Possible reason, not tested: the 64 mm wide cube around a spot already shows the patient's own liver. (3) In paper B the finder reaches too few of the never-marked tumours; the gain is ranking. (4) Limits: development data, one training per judge, finder settings and ball size chosen on development cases.

## 8. Next step: the test check (protocol fixed 2026-12-28, before any test file is made; the data lead's yes the same day)

Keep finder + judge in the simpler version **without own liver**. The test sets are opened once, with everything below fixed:

| | Paper A | Paper B |
|---|---|---|
| Test patients | 170 (release v1.1) | 222 main pairs; also the 234 extra pairs (appears / gone / clean) |
| nnU-Net partner | EXP-007b's test marks (five-model ensemble, portal-venous); second table: EXP-007a (4 phases) | model B's saved test marks |
| Judge | the five A_noown judges, mean of their class probabilities | B_noown |
| Common score | one regression fitted on all 673 development patients (nnU-Net's and the judge's held-out scores) | one regression fitted on the 138 main validation pairs |
| Pass mark | best F1 of the joined method on the development data, unchanged on test | the same (validation pass-mark list) |
| **Main measure** | FROC mean, tumours < 20 mm: joined − nnU-Net alone, 95 % interval over patients (2,000 resamples) | FROC mean, new tumours < 20 mm, strict view, main pairs: joined − model B, over patients |
| **Confirmed when** | interval above 0 | interval above 0 |
| Also shown | all tumours, small tumours found at 0.5 / 1 / 2 false alarms per scan, never-marked tumours found, AP | the same; extra pairs: pair AUROC, share of clean pairs with a false alarm |

Known weak point, accepted: in paper A the test marks and scores are averages of five models, the regression was fitted on single-model scores. Whatever the result, it is reported; nothing is changed after it. The version with own liver is not run on the test.

**As built (2026-12-28, before any test file was made).** (1) The regression, the pass marks and the checksums of the judges are frozen in `results/EXP-013_test_frozen_*.json` and committed before the test scans are touched. (2) Finder, judge and joining run blind: they never open a tumour map; right or wrong is decided by the shared scorer only. (3) nnU-Net alone is scored first and must repeat its known test numbers, otherwise the job stops before the joined method is scored. (4) A second run is only possible with the same frozen files. (5) Clarification: "pair AUROC" on the extra pairs is the same for both methods by design, because the judge does not decide on pairs (model B's own pair score is kept, as on the development data); the joined method can only change marks and false alarms there. The same holds for the patient decision in paper A.

Tests on development cases: the blind finder gives the stored spots exactly (4 cases); the judge step repeats the stored scores (differences below 0.001, graphics card vs processor); the regression fitted on four patient groups and applied blind to the fifth repeats the stored joined scores exactly (paper B 33 pairs, 1,553 scores; paper A 12 patients, 574 scores; difference 0, all maps identical); the development path of `join.py` is unchanged (373 files identical); the complete evaluation job was rehearsed on 60 development patients and the 138 + 60 validation pairs (nnU-Net alone repeats its known numbers; both stop guards work).

**Result of the test check (2026-12-28, opened once, jobs 8133260 / 61 / 66 blind, 8133962 scoring, 8133964 pictures; nnU-Net alone repeated its known numbers; main numbers recounted with separate code).** Tables: `results/EXP-013_test_summary.md`, `results/EXP-013_test_B_pairs.md`.

| FROC mean, targets < 20 mm | nnU-Net alone | + finder and judge | Difference (95 % interval over patients) | Confirmed by the rule? |
|---|---|---|---|---|
| **Paper A (main)**, 170 patients, 78 small tumours, portal-venous nnU-Net | 0.799 | 0.815 | +0.017 (−0.017 to +0.044) | **no** |
| Paper A, second table, 4-phase nnU-Net | 0.760 | 0.806 | +0.046 (+0.002 to +0.081) | no rule: a hint only |
| **Paper B (main)**, 222 pairs, 674 small new tumours, model B | 0.666 | **0.749** | **+0.083 (+0.056 to +0.112)** | **yes** |

| Paper B at the frozen pass marks | Model B | + judge | Difference (95 % interval) |
|---|---|---|---|
| New tumours found, of 744 | 541 (73 %) | 564 (76 %) | +3.1 points (+1.1 to +5.0) |
| False alarms per pair | 0.80 | 0.84 | +0.04 (−0.10 to +0.21) |
| Clean follow-ups with a false alarm (113) | 52 % | **37 %** | −15 points (−25 to −7) |
| Tumour-gone follow-ups with a false alarm (48) | 65 % | 48 % | −17 points (−29 to −6) |
| Tumours that appear in a clean liver found (355) | 55 % | 55 % | 0 (−2 to +2) |

Reading: (1) paper B: the judge sorts model B's marks better; it does not find what model B never marks (0 of 100 at one false alarm per pair). It lowers the false alarms on clean livers, which EXP-012 could not do. (2) Paper A: the gain is in the expected direction but not proven. The five-model nnU-Net overlooks only 12 of 78 small test tumours (development: 65 of 263), so there is little to add, and 78 tumours are few. The second table must not replace the main one. Nothing is changed after this result.

## 9. Files

- Test check: `freeze_test.sh`, `judge_test.py/.sh`, `evaluate_test.sh`, `summarise_test.py`, `pictures_test.sh`; blind modes in `make_spots.py` (`A_test`, `B_test`) and `join.py` (`--freeze`, `--frozen`)
- `new_finds.py` pictures of the never-marked tumours; `pretests/` the measurements of 25 Dec that led to this experiment
- `spots.py` finder; `make_spots.py/.sh` data; `judge.py/.sh` network, training, scoring; `join.py` common score; `evaluate.sh`, `summarise_013.py`
- Big files stay on the cluster: `work/exp013/` (temporary), `checkpoints/EXP-013/`, `outputs/experiments/EXP-013/`

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
