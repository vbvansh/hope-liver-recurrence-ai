# EXP-016: Is the liver cancer back? Our own two-scan network with a memory of the original tumour

| Field | Value |
|---|---|
| ID | EXP-016 |
| Owner | data-lead |
| Status | **running: step 1 (memory map) ready to run, plan and architecture as below** <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-30 / – |
| Parent experiment | EXP-011 (nnU-Net on both scans), EXP-013 (spot finder + spot checker), EXP-014, EXP-015 |
| Data | CancerVerse, all five batches ("round 2"), portal-venous scan pairs with a reliable alignment: training 1,685 pairs / 670 patients / 5,697 new tumours, validation 263 / 107 / 727, test 488 / 189 / 1,345. Practice without labels: 5,791 scans of training patients, any phase |
| Split evaluated | validation for every choice, then the whole test set (data lead, 2026-12-30: one test set, used after every experiment) |

**Names.** nnU-Net = on both scans. Today's best method = nnU-Net + spot finder + spot checker (EXP-013). New model = the network of this experiment.

## 1. Question

A patient was treated for liver cancer. Is the cancer back on today's scan (yes / no), and where: at the original place (local, at most 10 mm) or elsewhere in the liver?

Why the memory: 52 % of a patient's returning tumours lie at the original place, random liver places 6 % (67 patients), and today's best method finds only 14 of 39 local and 15 of 34 other returning tumours (older test pairs). It sees the last two scans only; after a clean scan it cannot know where the cancer was.

| Recurrence group (scan history, treatment words in reports; `recurrence_group.py`) | Training | Validation | Test |
|---|---|---|---|
| Patients / pairs / new tumours | 105 / 165 / 692 | 19 / 40 / 210 | 27 / 49 / 226 |
| Yes / no question: pairs back / not back | 84 / 132 | 11 / 13 | 22 / 34 |

## 2. Architecture

Encoder + decoder, because the answer must say where. Not nnU-Net.

| Part | What | Why |
|---|---|---|
| Encoder | one residual 3D CNN (building blocks of nnU-Net's ResEnc family), the same weights for both scans | CNNs were not beaten by transformers in a fair comparison (arXiv 2404.09556), and we have 670 training patients |
| Practice | rebuilds hidden small cubes of our own scans, no labels | the best pre-training for 3D detectors: 0 to +2.4 FROC points (arXiv 2509.15947) |
| Compare | attention: every place of the new scan looks at about 8 mm around the same place of the last scan | the liver moves; comparing voxel by voxel was weak on liver CT (PMLR 301, LiFE-Net) |
| Memory | map with two marks (tumour still visible on the last scan / was here and is gone), enters at the compare step | see section 1. Two marks, otherwise the model learns that a marked place is never new |
| Decoder and answers | small CNN decoder; one point with a score per new tumour, and one score per scan pair ("is it back?") | a small tumour counts as much as a large one |

## 3. Steps

| Step | What | State |
|---|---|---|
| 1 | Memory maps of all pairs (`memory_map.py`, `memory.sh`): 385 missing alignments in the histories first | **done 2026-12-30** (jobs 8151963, 8151964): 377 of 385 links aligned; all 2,436 used pairs have a map, 26 with an incomplete history (before: 434), recurrence pairs 3 of 254 (before: 85); 194 recurrence pairs have a place that is gone |
| 2 | nnU-Net on both scans, trained again on all batches, **with and without the memory map**: the new reference, and the first answer to question 1 | next |
| 3 | **New model** (`network.py`, `new_model.py`, 41.6 M weights): practice, then training on all new tumours; with / without map, with / without practice; three seeds each later | code tested in miniature (centres stay on their tumours in 67 of 67 cases after turning and moving; a perfect answer hits 8 of 8 tumours; practice, training, continuing, prediction and scoring run); **GPU smoke test passed 2026-12-30 (job 8152054, A100)**; cache 8152053 complete (2,436 pairs) |
| 3b | Next for the new model: fewer false alarms on clean livers (more clean pairs in the training, an own yes / no answer) | proposed 31 Dec |
| 4 | **Published methods** as nnU-Net trainers on our pairs (`trainers/nnUNetTrainer_Published.py`, `published.sh`): Difference Weighting (the authors' formula and wiring, compared with their public code line by line), LiFE-Net (rebuilt from the full paper, no public code), SimU-Net (rebuilt from the abstract, the authors' open follow-up paper and the public R2U-Net code; **the full paper is not open to us, details unchecked**), a one-scan tumour finder for Auto-MBT (its matching follows). Only the network differs from our nnU-Net run. Sources and differences: `docs/notes/2026-12-31_published_methods_check.md` | tested (learning step and output sizes); jobs next |
| 5 | **Ablation:** 2 without map, 3 without practice, 4 map from the last scan only, 5 without looking around, 6 without the last scan | 2 and 3 running; 4 to 6 tested, jobs next |
| 6 | Spot checker trained again on round 2 | open |

The check of 30 Dec ("step 0": spot checker at the 46 places nobody looked at) is dropped: it was meant to decide whether to build, and that is decided.

Tests of step 1: carrying places onto the later scan repeats the stored maps (10 pairs, 1 voxel different in total); local / elsewhere agrees with the independent back-tracking of `original_place.py` for 13 of 13 returning tumours.

## 4. How to run

```
qsub -N hope_mem_links -t 1-39 -tc 25 experiments/EXP-016_searcher/memory.sh links
qsub -N hope_mem_maps -t 1-20 -hold_jid hope_mem_links experiments/EXP-016_searcher/memory.sh maps
# step 3: the new model (the method)
qsub -N hope_new_cache -t 1-20 experiments/EXP-016_searcher/cache.sh
qsub -N hope_new_smoke    -hold_jid hope_new_cache    experiments/EXP-016_searcher/run.sh smoke
qsub -N hope_new_practice -hold_jid hope_new_smoke    experiments/EXP-016_searcher/run.sh practice
qsub -N hope_new_train    -hold_jid hope_new_practice -t 1-3 experiments/EXP-016_searcher/run.sh train
# ablation 4 to 6, and the published methods
qsub -N hope_new_abl -t 4-6 experiments/EXP-016_searcher/run.sh train
for m in DiffWeighting SimUNet LiFENet Finder; do qsub -N hope_pub_$m experiments/EXP-016_searcher/published.sh $m; done
# step 2: datasets 521 (without map) and 522 (with map), nnU-Net on both, one table
qsub -N hope_r2_prep -hold_jid hope_mem_maps experiments/EXP-016_searcher/prepare.sh
qsub -N hope_run_nn    -hold_jid hope_r2_prep -l h_rt=48:00:00 -l 'gpu=true,gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100' experiments/nnunet_run.sh EXP-016-nnunet     nnUNetResEncUNetMPlans nnUNetTrainer 521
qsub -N hope_run_nnmap -hold_jid hope_r2_prep -l h_rt=48:00:00 -l 'gpu=true,gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100' experiments/nnunet_run.sh EXP-016-nnunet-map nnUNetResEncUNetMPlans nnUNetTrainer 522
qsub -hold_jid hope_run_nn,hope_run_nnmap experiments/EXP-016_searcher/evaluate.sh memory-map_nnunet "EXP-016-nnunet:521=nnU-Net, both scans" "EXP-016-nnunet-map:522=nnU-Net, both scans + memory map"
```

### Training settings and audit (2026-12-30, 20:00, before the training started)

| | New model | nnU-Net (all runs) |
|---|---|---|
| Optimiser | AdamW, learning rate 3e-4, 500 steps warm-up, cosine to 0 | SGD with momentum 0.99, 0.01 falling to 0 |
| Against overfitting | weight decay 0.03, moving average of the weights, flips, turns up to 15 degrees, size 0.85 to 1.15, brightness, noise, last scan moved by up to 3 mm | weight decay 3e-5, nnU-Net's standard variations |
| Length | 60,000 steps of 6 crops | 1,000 epochs of 250 steps of 2 crops |
| Watched | loss on fixed crops of known and of unseen patients every 1,000 steps (`log.csv`) | training and validation loss every epoch |

Checked from the files: no patient in two groups (also by the hospital's patient id of every scan), practice scans from training patients only, the memory map uses earlier scans only, both nnU-Net datasets hold the same pairs. Turns and size changes were added after this audit (before: flips and quarter turns only); 50 of 50 centres stay on their tumours.
**Fairness to state in the paper:** the memory map comes from the outlines of the earlier scans drawn by people; methods without the map do not get this information. Therefore nnU-Net is trained with the map too, and the map has to be tried with outlines found by an AI as well.

## 5. Evaluation (written 2026-12-30, before any training)

Shared scorer 1.4, new tumours, strict view (a mark on an old tumour is a false alarm), IoU ≥ 0.1, one-to-one; intervals by bootstrap over patients (2,000). Settings and pass marks from validation only.

| Question | Measure | Yes when |
|---|---|---|
| **1 (main). Does the memory map help to find recurrences?** | recurrence group of the test set: FROC mean of the new tumours, with − without map, mean of the seeds | 95 % interval above 0, and all new tumours of the test set not worse than −0.02 (lower limit) |
| 2. Did the practice help? | validation, all new tumours < 20 mm: FROC mean, with − without | interval above 0 |
| 3. Better than today's best method (trained again on the same data)? | recurrence group of the test set: FROC mean; and AUROC of "is it back?" | interval above 0, each reported separately |
| 4. Better than the published methods? | the same two measures against each of the four methods and nnU-Net | reported whatever comes out |

Always shown: local and elsewhere separately; back yes / no at the pass mark; HCC patients; all new tumours; clean pairs with a false alarm; pairs with a complete and an incomplete history separately.
Starting point (today's best method, trained on batches 1 to 3, older test pairs): AUROC "is it back?" 0.764 (0.61 to 0.89), 13 of 19 yes, 21 of 34 no.
**Stop date for the new model: 12 January 2027.**
Known limits: few recurrences (wide intervals); treatment is inferred from the scan history and from words, not listed in the data; a "returning" tumour may only have been left without an outline on the scan in between; the test set is scored after every experiment, so small gains need care.

## 6. Results

**First results, 2026-12-31 (one training each; full tables: `results/new_model_first.md`, `results/new_model_against_todays_best_359_pairs.md`).**

| Recurrence group | Validation, 40 pairs, 210 new tumours | Test, 49 pairs, 226 new tumours |
|---|---|---|
| New model, FROC mean | **0.735** | **0.627** |
| New model without the map | 0.647 | 0.570 |
| Map helps by (95 % interval) | +0.088 (+0.021 to +0.168) | +0.058 (−0.001 to +0.105) |
| Found, with / without map | 146 / 121 | 162 / 127 |
| Local, with / without | 9 / 5 of 16 | 31 / 21 of 44 |
| Elsewhere, with / without | 17 / 16 of 21 | 26 / 18 of 42 |

All new tumours of the test set (488 pairs, 1,345): FROC mean 0.742 with, 0.702 without the map (+0.040, +0.011 to +0.062).

| The same 359 older test pairs | Recurrence group, FROC mean | Local found | All new tumours, FROC mean | "Is it back?" AUROC |
|---|---|---|---|---|
| Today's best method (trained on batches 1 to 3 only) | 0.495 | 14 of 39 | 0.677 | 0.764 |
| New model without map | 0.569 | 17 of 39 | 0.695 | 0.728 |
| **New model** | **0.614** (+0.119, +0.044 to +0.265) | **27 of 39** | **0.721** (+0.044, +0.011 to +0.083) | 0.780 (+0.016, −0.126 to +0.165) |

Rule of question 1: not decided yet (the rule asks for the mean of three seeds; with one training the test interval just touches 0). Today's best method has learned from fewer patients, so that comparison is not fair yet.

**Weak point: false alarms on clean livers.** Clean test pairs with a false alarm: 54 of 73 with the map, 34 of 73 without. "Is it back?" at the pass mark: 19 of 22 yes, but only 9 of 34 no. Of the 135 false marks 42 lie within 10 mm of a place where cancer was (without the map 9 of 62), 63 in patients without any such place. On validation the AUROC of "is it back?" is only 0.580 (24 pairs). So the new model finds more recurrences, but it does not decide better whether there is one.

## 7. What we learned

–

## 8. Next step

EXP-017 (where will it come back?) starts from the trained encoder of this experiment.

## 9. Files

- `memory_map.py`, `memory.sh`: step 1
- `make_datasets.py`, `prepare.sh`: step 2, the two datasets (all used pair types are trained on, also those whose last scan is clean; EXP-011b used pairs with tumours on both dates only)
- `network.py`, `new_model.py`, `cache.sh`, `run.sh`: step 3, the new model
- `trainers/nnUNetTrainer_Published.py`, `published.sh`: step 4, the published methods
- `evaluate.sh`, `summarise.py`: one table for any number of methods, recurrence first
- `../EXP-011_longitudinal-new-tumours/recurrence_group.py`, `original_place.py`: groups, local or elsewhere

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
