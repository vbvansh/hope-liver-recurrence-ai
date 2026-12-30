# EXP-016: The searcher: our own two-scan detector for new liver tumours that first learns from our scans without labels

| Field | Value |
|---|---|
| ID | EXP-016 |
| Owner | data-lead |
| Status | **planned: rules proposed 2026-12-30, waiting for the data lead's yes; no code, no training yet** <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-30 / – |
| Parent experiment | EXP-011 (model B = nnU-Net on both scans), EXP-013 (the helper = finder + judge), EXP-015 (where small new tumours are lost) |
| Data | Round 2 = all five CancerVerse batches, portal-venous scan pairs with a reliable alignment: 1,685 training pairs (670 patients, 5,697 new tumours, 4,988 of them < 20 mm), 263 validation pairs (107 patients, 727 new tumours, 630 < 20 mm); pre-training: all usable scans of the training patients (5,791 scans, 2,243 patients), any contrast phase |
| Phases used | portal-venous on both dates (pre-training: all) |
| Split evaluated | validation for every choice, then the whole test set (488 pairs; data lead, 2026-12-30) |
| Code commit | – |

**Words used here** (plain names of 2026-12-30 first, older names in brackets). **nnU-Net** = on both scans (model B). **Spot finder** (finder) = a formula that marks up to 400 dark spots, no training. **Spot checker** (judge) = the small network of EXP-013 that looks at one marked place and scores "new tumour, old tumour or nothing"; it is not nnU-Net. **Today's best method** = nnU-Net + spot finder + spot checker (model B + helper). **New model** (the searcher) = the network of this experiment; it searches and recognises by itself, without the three parts above.

## 1. Question and hypothesis

Can a detector of our own, which is not nnU-Net, looks at both scans of a patient and has first learned from thousands of our scans without labels, find small new tumours that today's best method (model B + helper) misses?

What we know (validation, 138 pairs, 360 small new tumours, one false alarm per pair):

| Fact | Number | Source |
|---|---|---|
| Missed by the best method | 95; model B never marks 76 of them | EXP-015 |
| ... of these 76 the finder reaches / nobody looks at | 30 / 46 | EXP-015 |
| **... of the 30 that the finder reaches, found in the end** | **0 of 30 at one false alarm per pair, 4 at two**; the judge gives 7 of them more than 0.5 (median 0.26) | EXP-013, EXP-015 |
| Finder + judge without nnU-Net, FROC mean < 20 mm | 0.576; model B alone 0.612; both together 0.693 | EXP-013, view B_011b |

So two things are missing: a look at these places **and** the ability to recognise them. A longer list of spots alone will probably not be enough. The searcher therefore has to search and recognise in one network. The third row is the reason for step 0 below.

Expected size of the effect: small. In a published comparison, 3D detectors gained 0 to 2.4 FROC points from this kind of pre-training (Eckstein et al. 2025, arXiv 2509.15947).

## 2. What is new compared with the parent

| Part | nnU-Net (model B) | The searcher |
|---|---|---|
| Task it learns | colour every tumour voxel; large tumours weigh more | put one point on every tumour; a 6 mm tumour counts as much as a 60 mm one |
| The two scans | stacked as two channels; compared voxel by voxel | the same eye reads both scans; every place is compared with its **neighbourhood** (about 8 mm) in the earlier scan, because the alignment of a breathing liver is never perfect |
| Before the labels | starts from zero | has already learned what livers look like, and how they look on two dates, from our own scans |

## 3. Setup (proposal)

| Item | Value |
|---|---|
| Step 0, check before building | no training: put spots exactly on the 46 places nobody looks at (stored validation pairs of round 1), let today's judge score them, join and count as always. Answers: what would a perfect list of spots gain? |
| Step 1, references | model B and the helper's judge trained again on round 2's training pairs, otherwise unchanged. Every comparison below uses these, so all methods have the same training patients |
| Step 2, learning without labels | small cubes (about 8 mm) of the later scan are hidden; the network rebuilds them from the rest and from the earlier scan (where a patient has one scan only: from the rest). Training patients only |
| Step 3, learning to find | output: a map of the whole liver with one peak per new tumour (second map: tumours that were already there) and its size; unsure tumours left out. All usable pair types, as for the judge |
| Runs | with step 2 and without it, three seeds each, everything else identical |
| Joining and scoring | peaks = spots, so EXP-013's joining and the shared scorer are reused; the common score also sees the searcher's own score |

Why hiding small cubes: rebuilding hidden parts was the best pre-training for 3D detectors, contrastive learning did not help (arXiv 2509.15947); in lesion tracking a two-scan network trained from zero was worse than a one-scan network (Dice 54.0 against 55.8) and useful only after pre-training, there on synthetic scan pairs with outlines (Kirchhoff et al. 2026, arXiv 2605.23118); predicting compressed features of large patches loses small lesions (arXiv 2610.13237).
Why a neighbourhood: on liver CT, Difference Weighting (compares voxel by voxel) was below plain stacking (detection mAP 0.603 against 0.641), which its testers explain with imperfect alignment (LiFE-Net, Yassine et al., PMLR 301; trained on synthetic tumours, 110 real test pairs, intervals overlap). Looking at a neighbourhood of the earlier scan is published for lymphoma on PET/CT (LAS-Net, PMC11042444): the idea alone is not new, its use for new liver tumours has to be checked before any claim.

## 4. How to run

Nothing yet.

## 5. Evaluation (rules written 2026-12-30, before any code or training)

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 14 Dec 2026)** | new tumours, strict view (a mark on an already-there tumour is a false alarm); unsure ones neutral |
| Evaluation code | `evaluation/scorer.py` 1.4; intervals by bootstrap over patients (2,000 resamples) |
| Lesion matching rule (fixed) | IoU ≥ 0.1, one-to-one |
| Data for all rules | validation pairs of round 2, tumours on both dates (main set); the clean pairs next to it |

**Step 0 (before building):**

| Found at one false alarm per pair, of the 46 | Reading | Next |
|---|---|---|
| 10 or more | a better search alone already helps | build as planned |
| fewer than 10 | today's judge does not recognise them even at the right place; only a network that recognises better can help, the gain is uncertain | the data lead decides: build the searcher, or go to the risk map (EXP-017) first |

**After the training:**

| Question | Measure: FROC mean, new tumours < 20 mm | Yes when |
|---|---|---|
| **1 (main). Does the searcher make the best method better?** | (model B + helper + searcher) − (model B + helper) | 95 % interval above 0 |
| 2. Is it the learning without labels? | searcher alone: with − without step 2, mean of three seeds each | interval above 0 |
| 3. Can we do without nnU-Net? | new model alone − nnU-Net alone (simplified 2026-12-30 before any code; first version: searcher + judge − model B) | interval above 0 = better without nnU-Net; interval includes 0 = not decided, both reported; below 0 = nnU-Net stays a part of the method |

| Result | Next |
|---|---|
| 1 yes | the searcher joins the final method; the pre-training may be claimed only if 2 is also yes |
| 1 no, 3 above 0 | a simpler method without nnU-Net is an option for the paper: the data lead decides |
| 1 no, 3 not above 0 | stop, report it as a finding; its pre-trained eye is reused for the risk map |

**Changes, 2026-12-30, before any code.** Decided by the data lead: (1) all 488 test pairs are one test set, scored after the validation decision of every experiment; choices only on validation. (2) Main question = recurrence: a patient treated for liver cancer before gets cancer again, local (at most 10 mm from the original place) or elsewhere; reported as yes / no per scan pair and as tumours found, in total, local and elsewhere. (3) Compared with SimU-Net, Difference Weighting, Auto-MBT and LiFE-Net on the same pairs. Proposed, waiting for his yes: (4) **memory map:** the places of all earlier tumours of the patient, carried onto the new scan, as an extra input of the new model, because returning tumours lie at the original place in 52 % per patient (random liver points 6 %); fourth comparison: new model with against without the map, on the recurrence group. The map has two marks: tumour still visible on the last scan / tumour was here and is gone on the last scan; with one mark the model would learn that a marked place is never new. (5) Decisions on all new tumours of the validation pairs, because validation holds only 19 recurrence patients; the recurrence result always next to it. Starting point, today's best method on the older test pairs: AUROC 0.764 (0.61 to 0.89); local 14 of 39, elsewhere 15 of 34 returning tumours found.

Always shown: share of model B's never-marked small tumours reached with 50 / 100 / 200 / 400 spots per pair (searcher against finder); < 10 mm separately; clean pairs with a false alarm; HCC patients separately.
**Stop date: 12 January 2027.** What exists then is evaluated; no extension, because no new method may start after 31 January.
Known limits: validation has been used for many decisions, the test set is scored after every experiment, so small gains need care; labels come from rule D4, not from a radiologist; portal-venous pairs only.

## 6. Results

–

## 7. What we learned

–

## 8. Next step

EXP-017, the risk map (from the earlier scan alone: where will a tumour appear?), with the eye trained here.

## 9. Files

- This card only (nothing built).

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
