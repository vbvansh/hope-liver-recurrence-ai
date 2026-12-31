# EXP-016: Is the liver cancer back? Our own two-scan network with a memory of the original tumour

| Field | Value |
|---|---|
| ID | EXP-016 (track 2) |
| Owner | data-lead |
| Status | **running: trained once, first results; own yes / no answer and fewer false alarms still open** <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-30 / – |
| Parent experiment | EXP-011, EXP-013, EXP-014, EXP-015 |
| Data | CancerVerse, all five batches ("round 2"), portal-venous scan pairs with a reliable alignment: training 1,685 pairs / 670 patients / 5,697 new tumours, validation 263 / 107 / 727, test 488 / 189 / 1,345. Practice without labels: 5,791 scans of training patients, any phase |
| Split evaluated | validation for every choice, then the whole test set (data lead, 2026-12-30: one test set, used after every experiment) |

**EXP-016 is only this network** (data lead, 2026-12-31). Comparison and ablation: `../TRACK-1_comparison-and-ablation/`. nnU-Net with / without the memory map: `../TRACK-3_small-tests/`.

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
| 1 | Memory maps of all pairs (`memory_map.py`, `memory.sh`) | done 2026-12-30: 377 of 385 missing links aligned; all 2,436 used pairs have a map, 26 with an incomplete history, recurrence pairs 3 of 254; 194 recurrence pairs have a place that is gone |
| 2 | Practice, then training on all new tumours (`network.py`, `new_model.py`, 41.6 M weights) | done 2026-12-31, one training |
| 3 | Own yes / no answer per scan pair (today: the score of the strongest point) and more clean pairs in the training, against false alarms on clean livers; 40,000 steps | next |
| 4 | Three seeds of the final version | after step 3 |

Tests of step 1: carrying places onto the later scan repeats the stored maps (10 pairs, 1 voxel different in total); local / elsewhere agrees with the independent back-tracking of `original_place.py` for 13 of 13 returning tumours. Tests of step 2: centres stay on their tumours in 67 of 67 cases after turning and moving; a perfect answer hits 8 of 8 tumours; GPU smoke test passed (job 8152054).

## 4. How to run

```
qsub -N hope_mem_links -t 1-39 -tc 25 experiments/EXP-016_searcher/memory.sh links
qsub -N hope_mem_maps -t 1-20 -hold_jid hope_mem_links experiments/EXP-016_searcher/memory.sh maps
qsub -N hope_new_cache -t 1-20 experiments/EXP-016_searcher/cache.sh
qsub -N hope_new_smoke    -hold_jid hope_new_cache    experiments/EXP-016_searcher/run.sh smoke
qsub -N hope_new_practice -hold_jid hope_new_smoke    experiments/EXP-016_searcher/run.sh practice
qsub -N hope_new_train    -hold_jid hope_new_practice -t 1 experiments/EXP-016_searcher/run.sh train
```

### Training settings and audit (2026-12-30, 20:00, before the training started)

| | EXP-016 | nnU-Net (all runs) |
|---|---|---|
| Optimiser | AdamW, learning rate 3e-4, 500 steps warm-up, cosine to 0 | SGD with momentum 0.99, 0.01 falling to 0 |
| Against overfitting | weight decay 0.03, moving average of the weights, flips, turns up to 15 degrees, size 0.85 to 1.15, brightness, noise, last scan moved by up to 3 mm | weight decay 3e-5, nnU-Net's standard variations |
| Length | 60,000 steps of 6 crops | 1,000 epochs of 250 steps of 2 crops |
| Watched | loss on fixed crops of known and of unseen patients every 1,000 steps (`log.csv`) | training and validation loss every epoch |

Checked from the files: no patient in two groups (also by the hospital's patient id of every scan), practice scans from training patients only, the memory map uses earlier scans only, both nnU-Net datasets hold the same pairs. Turns and size changes were added after this audit (before: flips and quarter turns only); 50 of 50 centres stay on their tumours.
**Fairness to state in the paper:** the memory map comes from the outlines of the earlier scans drawn by people; methods without the map do not get this information. Therefore nnU-Net is trained with the map too, and the map has to be tried with outlines found by an AI as well.

## 5. Evaluation (written 2026-12-30, before any training)

Shared scorer 1.4, new tumours, strict view (a mark on an old tumour is a false alarm), IoU ≥ 0.1, one-to-one; intervals by bootstrap over patients (2,000). Settings and pass marks from validation only. The four questions with their rules (memory map, practice, today's best method, published methods) are in the card of track 1, unchanged.

Always shown: local and elsewhere separately; back yes / no at the pass mark; HCC patients; all new tumours; clean pairs with a false alarm; pairs with a complete and an incomplete history separately.
**Stop date: 12 January 2027.**
Known limits: few recurrences (wide intervals); treatment is inferred from the scan history and from words, not listed in the data; a "returning" tumour may only have been left without an outline on the scan in between; the test set is scored after every experiment, so small gains need care.

## 6. Results (2026-12-31, one training; `results/new_model_first.md`)

| | Validation | Test |
|---|---|---|
| Recurrence group: pairs / new tumours | 40 / 210 | 49 / 226 |
| FROC mean | 0.735 | 0.627 |
| Found | 146 | 162 |
| Local | 9 of 16 | 31 of 44 |
| Elsewhere | 17 of 21 | 26 of 42 |
| "Is it back?" AUROC | 0.580 (24 pairs) | 0.787 (56 pairs) |
| Right yes / right no | 9 of 11 / 3 of 13 | 19 of 22 / 9 of 34 |
| All new tumours, FROC mean | 0.620 | 0.742 |

**With the final definition of recurrence (data lead, 2026-12-31: liver cancer before, last scan clean, new tumour today; yes and no pairs together):** FROC mean 0.548 on the test set (56 pairs; 77 of 110 returning tumours found, local 31 of 44, elsewhere 26 of 42; 1.59 false alarms per pair), 0.493 on validation (24 pairs; 45 of 73).

**Weak point: false alarms on clean livers**, in 54 of 73 clean test pairs. Of the 135 false marks 42 lie within 10 mm of a place where cancer was, 63 in patients without any such place. So EXP-016 finds recurrences, but does not decide well whether there is one.

## 7. What we learned

–

## 8. Next step

Step 3. EXP-017 (where will it come back?) starts from the trained encoder and does not have to wait.

## 9. Files

- `memory_map.py`, `memory.sh`: memory maps
- `network.py`, `new_model.py`, `cache.sh`, `run.sh`: the network, practice, training, prediction
- `evaluate.sh`, `summarise.py`: the evaluation, shared by all tracks
- used by tracks 1 and 3, here until the submitted jobs have finished: `published.sh`, `train_direct.sh`, `predict_direct.py`, `trainers/`, `make_datasets.py`, `prepare.sh`
- `../EXP-011_longitudinal-new-tumours/recurrence_group.py`, `original_place.py`: groups, local or elsewhere

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
