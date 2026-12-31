# Track 1: comparison and ablation for paper B

**The three tracks of paper B (data lead, 2026-12-31).** Track 1: comparison and ablation. Track 2: EXP-016, then EXP-017, then EXP-018 and so on. Track 3: small useful tests. Each track runs on its own.

Two tables of the paper. Both use the same scan pairs, the same rules and the same scorer (`../EXP-016_searcher/evaluate.sh`). Our row in both tables is EXP-016.

## 1. Comparison: is EXP-016 better than the published methods?

| Method | Source of our code | State |
|---|---|---|
| Difference Weighting (2024) | the authors' formula and wiring, compared with their public code line by line | ready to train |
| LiFE-Net (2026) | rebuilt from the full paper, no public code | ready to train |
| SimU-Net (2023) | rebuilt from the abstract, a follow-up paper of the authors and the public R2U-Net code; **full paper not read yet** | ready to train |
| Auto-MBT (2026) | needs a one-scan tumour finder (ready to train) and its matching step (rules in the note) | matching not written |
| Today's best method (EXP-013) | trained on batches 1 to 3 only | to be trained again on the same pairs |

Sources and differences: `docs/notes/2026-12-31_published_methods_check.md`. Only the network differs from our nnU-Net run; every method learns from the same pairs with the same schedule.

```
qsub -N hope_pub_dw   experiments/EXP-016_searcher/published.sh DiffWeighting
qsub -N hope_pub_simu experiments/EXP-016_searcher/published.sh SimUNet
qsub -N hope_pub_life experiments/EXP-016_searcher/published.sh LiFENet
qsub -N hope_pub_find experiments/EXP-016_searcher/published.sh Finder
qsub -N hope_pub_eval -hold_jid hope_pub_dw,hope_pub_simu,hope_pub_life experiments/EXP-016_searcher/evaluate.sh published "EXP-016-new=EXP-016" "EXP-016-pub-DiffWeighting=Difference Weighting" "EXP-016-pub-SimUNet=SimU-Net (re-implemented)" "EXP-016-pub-LiFENet=LiFE-Net (re-implemented)"
```

## 2. Ablation: which part of EXP-016 does the work?

One part is removed, the network is trained again. **If EXP-016 changes, this table has to be repeated with the final version.**

| EXP-016 without ... | Folder | State |
|---|---|---|
| the memory map | `EXP-016-new-nomap` | trained and scored |
| the practice step | `EXP-016-new-nopractice` | trained, not scored |
| the older places in the map (last scan only) | `EXP-016-new-nogone` | ready to train |
| looking around (same place only) | `EXP-016-new-nolook` | ready to train |
| the last scan | `EXP-016-new-nolast` | ready to train |

```
qsub -N hope_new_abl -t 4-6 experiments/EXP-016_searcher/run.sh train
qsub -N hope_abl_eval -hold_jid hope_new_abl experiments/EXP-016_searcher/evaluate.sh ablation "EXP-016-new=EXP-016" "EXP-016-new-nomap=Without map" "EXP-016-new-nopractice=Without practice" "EXP-016-new-nogone=Map from the last scan only" "EXP-016-new-nolook=Without looking around" "EXP-016-new-nolast=Without the last scan"
```

## 3. Rules (written 2026-12-30 before any training, moved here unchanged from the card of EXP-016)

| Question | Measure | Yes when |
|---|---|---|
| **1 (main). Does the memory map help to find recurrences?** | recurrence group of the test set: FROC mean of the new tumours, with − without map, mean of the seeds | 95 % interval above 0, and all new tumours of the test set not worse than −0.02 (lower limit) |
| 2. Did the practice help? | validation, all new tumours < 20 mm: FROC mean, with − without | interval above 0 |
| 3. Better than today's best method (trained again on the same data)? | recurrence group of the test set: FROC mean; and AUROC of "is it back?" | interval above 0, each reported separately |
| 4. Better than the published methods? | the same two measures against each of the four methods and nnU-Net | reported whatever comes out |


## 4. Results

First ablation result, 2026-12-31 (one training each; table `../EXP-016_searcher/results/new_model_first.md`):

| Recurrence group | Validation | Test |
|---|---|---|
| EXP-016, FROC mean | 0.735 | 0.627 |
| without the memory map | 0.647 | 0.570 |
| difference (95 % interval) | +0.088 (+0.021 to +0.168) | +0.058 (−0.001 to +0.105) |

Rule 1 is not decided yet: it asks for the mean of three seeds.
All new tumours of the test set (488 pairs, 1,345): 0.742 with, 0.702 without the map (+0.040, +0.011 to +0.062). Clean test pairs with a false alarm: 54 of 73 with, 34 of 73 without.

Against today's best method, the same 359 older test pairs (it has learned from fewer patients, so this is not fair yet; table `../EXP-016_searcher/results/new_model_against_todays_best_359_pairs.md`): recurrence group 0.614 against 0.495 (+0.119, +0.044 to +0.265); local recurrences found 27 against 14 of 39; all new tumours 0.721 against 0.677; "is it back?" AUROC 0.780 against 0.764 (+0.016, −0.126 to +0.165).

The scripts still lie in `../EXP-016_searcher/` (published.sh, train_direct.sh, predict_direct.py, trainers/, evaluate.sh, summarise.py), because jobs that are already submitted need them there; they move here when these jobs have finished.

---
No patient IDs, no private paths, no images or per-case tables in this card.
