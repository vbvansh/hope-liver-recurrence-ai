# EXP-013: Own-liver comparison: a spot finder and a small network that compares each spot with the same patient's own liver (and the earlier scan)

| Field | Value |
|---|---|
| ID | EXP-013 |
| Owner | data-lead |
| Status | planned (code tested 2026-12-25) <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-25 / – |
| Parent experiment | EXP-007 (paper A partner), EXP-011 / EXP-012 (paper B partner) |
| Data | Paper A: release v1.1, 673 training + validation patients. Paper B: CancerVerse follow-up pairs of EXP-011b + the clean pairs of EXP-012 |
| Phases used | portal-venous |
| Split evaluated | development data only: A five-fold cross-validation (EXP-007's patient groups), B validation pairs. **No test data in this experiment** |
| Code commit | see git log of this folder |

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
for v in A_007b A_007a B_011b; do qsub -hold_jid hope_e13_judge experiments/EXP-013_own-liver-comparison/evaluate.sh $v; done
qsub -hold_jid hope_e13_judge,hope_eval012 experiments/EXP-013_own-liver-comparison/judge_marks.sh
qsub -hold_jid hope_e13_marks experiments/EXP-013_own-liver-comparison/evaluate.sh B_012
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

Always reported: how many of nnU-Net's never-marked small tumours are found at the same number of false alarms; the reference baseline with 4 phases (view A_007a); the view with EXP-012 and the clean validation pairs (B_012). Known limits: dark spots only; the finder settings and the ball size were chosen on development cases; the common score's regression is cross-fitted on the development data.

## 6. Results

–

## 7. What we learned

–

## 8. Next step

–

## 9. Files

- `spots.py` finder; `make_spots.py/.sh` data; `judge.py/.sh` network, training, scoring; `judge_marks.sh` marks of EXP-012; `join.py` common score; `evaluate.sh`, `summarise_013.py`
- Big files stay on the cluster: `work/exp013/` (temporary), `checkpoints/EXP-013/`, `outputs/experiments/EXP-013/`

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
