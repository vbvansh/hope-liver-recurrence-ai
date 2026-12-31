# Track 1: comparison and ablation for paper B

**The three tracks of paper B (data lead, 2026-12-31).** Track 1: comparison and ablation. Track 2: EXP-016, then EXP-017, then EXP-018 and so on. Track 3: small useful tests. Each track runs on its own.

Two tables of the paper. Both use the same scan pairs, the same rules and the same scorer (`../EXP-016_searcher/evaluate.sh`). Our row in both tables is EXP-016.

**Everything about the comparison lies in one folder outside git (data lead, 2026-12-31): `<HOPE_ROOT>/comparative_study/`**, one folder per method (description, performance, figures, pictures of patients, predictions, scores, model) and one `README.md` that explains it all. Made and refreshed by `build_study.py` and `study.sh`:

```
qsub -N hope_study experiments/TRACK-1_comparison-and-ablation/study.sh
```

## 1. Comparison: is EXP-016 better than the published methods?

Worry of the data lead (2026-12-31): most of these methods have no public code; do we run them the right way? Proposal, his yes is open: start with the methods whose code is public, use the authors' own network files, train re-implemented ones only after their check, and mark them in the table.

| Method | Public code | How we run it | State |
|---|---|---|---|
| nnU-Net on both scans (baseline) | yes | the original program | **done**, results below |
| Difference Weighting (2024) | yes, Apache-2.0 | the authors' block, compared line by line | training since 2026-12-31, 13:52 (job 8156599), about 21 hours |
| CoactSeg (MICCAI 2023) | yes, MIT, github.com/ycwu1997/CoactSeg | the authors' network file unchanged; made for NEW lesions between two scans (brain MRI) | **on hold** (data lead, 2026-12-31) |
| LiFE-Net (2026) | no (the paper promises it, the repository is empty) | re-implemented from the full paper | waits: ask the authors |
| SimU-Net (2023) | no | re-implemented from the abstract, a follow-up paper and public R2U-Net code | waits: read the full paper, ask the authors |
| Auto-MBT (2026) | no | all formulas are in the supplement; needs a one-scan tumour finder | waits: matching not written |
| Today's best method (EXP-013) | own | trained on batches 1 to 3 only | to be trained again on the same pairs |

**Checks before a row goes into the paper:** (1) source of every part written down; (2) same pairs, schedule and scorer as every other row; (3) the training curve on validation rises like nnU-Net's; (4) re-implemented methods are marked "re-implemented"; (5) a weak result of a re-implemented method is reported as ours, not as a fault of the published method.

Sources and differences: `docs/notes/2026-12-31_published_methods_check.md`; e-mails to the authors: `docs/notes/2026-12-31_emails_to_authors.md`.

```
qsub -N hope_pub_dw   experiments/EXP-016_searcher/published.sh DiffWeighting
qsub -N hope_pub_simu experiments/EXP-016_searcher/published.sh SimUNet
qsub -N hope_pub_life experiments/EXP-016_searcher/published.sh LiFENet
qsub -N hope_pub_find experiments/EXP-016_searcher/published.sh Finder
qsub -N hope_pub_eval -hold_jid hope_pub_dw,hope_pub_simu,hope_pub_life experiments/EXP-016_searcher/evaluate.sh published "EXP-016-new=EXP-016" "EXP-016-pub-DiffWeighting=Difference Weighting" "EXP-016-pub-SimUNet=SimU-Net (re-implemented)" "EXP-016-pub-LiFENet=LiFE-Net (re-implemented)"
```

## 2. Ablation: which part of the final model does the work?

**Decision of the data lead (2026-12-31): the ablation is done at the end, on the final version only = the version with the best performance among all methods.** The version is chosen on validation. One part is removed, the network is trained again. The runs below belong to the first version of EXP-016; two of them exist already, the others are NOT started.

| EXP-016 without ... | Folder | State |
|---|---|---|
| the memory map | `EXP-016-new-nomap` | trained and scored |
| the practice step | `EXP-016-new-nopractice` | trained, not scored |
| the older places in the map (last scan only) | `EXP-016-new-nogone` | later, with the final version |
| looking around (same place only) | `EXP-016-new-nolook` | later, with the final version |
| the last scan | `EXP-016-new-nolast` | later, with the final version |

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

**Main measure since 2026-12-31, 14:10 (data lead: "we will proceed with that definition only"): recurrence = liver cancer before, last scan clean, new tumour today.** Measured on the "is it back?" pairs (yes and no together, so false alarms on clean livers count). He agreed to the definition before these numbers were calculated; the wider group of 30 Dec stays as a second table. Test 22 yes / 34 no pairs, 110 returning tumours; validation 11 / 13, 73.

| FROC mean (one training each) | Test | Difference to EXP-016 | Validation | Difference to EXP-016 |
|---|---|---|---|---|
| EXP-016 | 0.548 | | 0.493 | |
| EXP-016 without the memory map | 0.577 | +0.029 (−0.044 to +0.073) | 0.519 | +0.025 (−0.033 to +0.101) |
| nnU-Net | 0.357 | −0.191 (−0.361 to −0.081) | 0.364 | −0.129 (−0.222 to −0.019) |
| nnU-Net + memory map | 0.400 | −0.148 (−0.243 to −0.039) | 0.360 | −0.133 (−0.210 to −0.019) |

So with this measure the network of EXP-016 beats nnU-Net with and without the map on both sets. **The memory map itself gives no gain here:** it finds more returning tumours (77 instead of 56 of 110; local 31 instead of 21 of 44) but also more false alarms (1.59 instead of 0.66 per pair). Step 3 of EXP-016 has to keep the first and remove the second.

**The same with the wider group (main table until then), 2026-12-31 (one training each):** recurrence group, FROC mean: EXP-016 0.627 on the test set, nnU-Net 0.437 (difference 0.190, 0.080 to 0.322); validation 0.735 against 0.483 (0.252, 0.149 to 0.292). "Is it back?" AUROC on the test set 0.787 against 0.674 (0.114, −0.061 to 0.342: not proven).
**But nnU-Net with our memory map finds the recurrences of the test set as well as EXP-016** (0.643; difference 0.016 in its favour, −0.041 to 0.096), not on validation (0.599 against 0.735; −0.136, −0.158 to −0.055). It is clearly worse in "is it back?" (0.537) and over all new tumours of the test set (0.618 against 0.742). In this wider group a large part of the gain comes from the memory map: it helps to tell new from old tumours when an old one is still visible.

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
