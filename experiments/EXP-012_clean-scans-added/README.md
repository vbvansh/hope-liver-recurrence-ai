# EXP-012: Longitudinal: model B trained with clean scans added (tumour appears / gone / clean pairs)

| Field | Value |
|---|---|
| ID | EXP-012 |
| Owner | data-lead |
| Status | done <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-25 / 2026-12-26 |
| Parent experiment | EXP-011 (model B of EXP-011b) |
| Data | CancerVerse v1 + v2 batches 1–3 (the pair list of EXP-011, unchanged), standardised scans, 1 × 1 × 1 mm |
| Phases used | portal-venous on both dates |
| Split evaluated | validation, then test (the same test pairs as EXP-011b: opened a second time) |
| Code commit | see git log of this folder |

## 1. Question and hypothesis

Model B (later scan + aligned earlier scan) raises a false alarm in 52 % of the clean follow-ups and finds only 55 % of the tumours that appear in a clean liver. It was trained only on pairs with tumours on both dates, so it has never seen a clean liver. Does training on pairs with a clean scan fix this? Expected: fewer false alarms on clean follow-ups, more appearing tumours found, no loss on the main pairs.

## 2. What changes compared with the parent

Only the training pairs: model B's 733 + up to 466 pairs with a clean scan on at least one date (tumour appears 173, tumour gone 102, clean on both dates 191; a few % are left out for a doubtful alignment). Same network, plans, intensity normalisation, number of training steps, validation pairs and test pairs.

## 3. Setup

| Item | Value |
|---|---|
| Model / architecture | nnU-Net ResEnc M, 3d_fullres, 2 input channels, model B's plans moved unchanged (checked in the job) |
| Input | later scan + aligned earlier scan, patch 112 × 128 × 160, 1 mm |
| Labels | 1 new, 2 already there, 3 ignore (EXP-011a rule D4); a clean later scan has an all-zero label map |
| Training | 1,000 epochs × 250 steps, batch 2 (the number of steps does not grow with the data, so each old pair is seen less often) |
| Seeds | 1 (fold 0) |

## 4. How to run

```
qsub -t 1-53 -tc 25 experiments/EXP-011_longitudinal-new-tumours/align_pairs.sh --sets prior_not_outlined gone clean --splits train val --pvpv-only --store main prior_not_outlined gone clean
qsub -hold_jid hope_exp011a_align experiments/EXP-012_clean-scans-added/prepare_012.sh
qsub -N hope_run_012 -hold_jid hope_prep012 -l 'gpu=true,gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100' experiments/nnunet_run.sh EXP-012 nnUNetResEncUNetMPlans nnUNetTrainer 513
qsub -N hope_xpred_012 -hold_jid hope_run_012 experiments/EXP-011_longitudinal-new-tumours/predict_extra.sh C
# clean validation pairs, both models (second pass mark)
qsub -N hope_xval_012 -hold_jid hope_run_012 experiments/EXP-012_clean-scans-added/predict_clean_val.sh C
qsub -N hope_xval_011bB -hold_jid hope_prep012 experiments/EXP-012_clean-scans-added/predict_clean_val.sh B
qsub -hold_jid hope_run_012,hope_xpred_012,hope_xval_012,hope_xval_011bB experiments/EXP-012_clean-scans-added/evaluate_012.sh
```

## 5. Evaluation (written 2026-12-25, before any training)

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 14 Dec 2026)** | Lesion level: class 1 = **new** tumours; strict view: a mark on an already-there tumour (class 2) is a false alarm; class 3 = unsure / ignore, neutral |
| Evaluation code and version | `evaluation/scorer.py` 1.4 through EXP-011's `evaluate_011b.sh`; model B's saved candidates are reused |
| Lesion matching rule (fixed team rule, 26 Nov 2026) | IoU ≥ 0.1, one-to-one |
| Test pairs | main 222; appears 73, gone 48, clean 113 (= 234 extra pairs), as in EXP-011b |
| Pass marks | main tables: same rule and same validation pairs as model B. Second table: chosen on validation pairs that include clean scans, for both models |
| Intervals | 95 %, bootstrap over patients, 2,000 resamples |

Decision rule (accepted by the data lead 2026-12-25). It is a **success** when both hold:

| # | Measure (new model − model B) | Model B | Needed |
|---|---|---|---|
| 1 | "Is there any new tumour?", AUROC per pair on the 234 extra test pairs (needs no pass mark) | 0.748 | interval above 0 |
| 2 | Strict FROC mean of all new tumours on the 222 main test pairs | 0.654 | falls by no more than 0.05 |

**The review question "do the false alarms fall?"** is answered next to it: share of clean → clean pairs with a false alarm (model B 52 %) and false alarms per pair (1.02), each with its interval; the same for tumour gone (65 %, 1.23); and appearing tumours found (55 %).

| Result | Next |
|---|---|
| both hold | the clean pairs stay in every later training; train model A the same way before writing up, so that "earlier scan or not" is compared fairly |
| 1 holds, 2 fails | too many clean pairs: fewer of them per training step |
| 1 fails | missing clean scans were not the reason; look at the false-alarm pictures (vessels, alignment, treated areas) |

## 6. Results

Data as built: 1,177 training pairs = 733 of model B + 444 with a clean scan (appears 163, gone 96, clean 185; 20 left out for a doubtful alignment, 2 not aligned). Test pairs opened a second time (2026-12-26), once. Model B's pass marks and numbers came out exactly as in EXP-011b. Full tables: `results/EXP-012_summary.md`, `EXP-012_compare_*.md`.

| Decision rule | Model B | B + clean scans | Difference (95 % interval) | Holds? |
|---|---|---|---|---|
| 1. "Any new tumour?", AUROC per pair, 234 extra pairs | 0.748 | 0.759 | +0.012 (−0.021 to +0.044) | **no** |
| 2. Strict FROC mean, 222 main pairs, falls by ≤ 0.05 | 0.654 | 0.617 | −0.037 (−0.055 to −0.012) | yes, but clearly lower |

**Not a success.** Do the false alarms fall?

| Test pairs | Same pass-mark rule: B → new | Second pass mark (validation incl. clean scans): B → new |
|---|---|---|
| Clean → clean: pairs with a false alarm | 52 → 53 % (+0.9 points, −7 to +8) | 48 → 36 % (−11.5, −20 to −4) |
| Clean → clean: false alarms per pair | 1.02 → 1.05 | 0.87 → 0.66 |
| Tumour gone: pairs with a false alarm | 65 → 71 % | 62 → 54 % |
| Tumour appears: new tumours found | 55 → 57 % | 53 → 51 % |
| Main pairs: new tumours found | 73 → 75 % | 69 → 61 % (−7.9, −11 to −4) |
| Main pairs: false alarms per pair | 0.80 → 1.20 | 0.64 → 0.72 |

Fair comparison: both models set so that they find the same share of the 744 new tumours of the main test pairs (`equal_share.py`; describes the finished test, nothing is chosen from it):

| Both find | Clean pairs with a false alarm, B → new | Tumour-gone pairs with one | False alarms per main pair |
|---|---|---|---|
| 61 % | 35 → 37 % | 60 → 54 % | 0.49 → 0.72 |
| 65 % | 41 → 42 % | 62 → 62 % | 0.55 → 0.85 |
| 69 % | 48 → 45 % | 62 → 67 % | 0.65 → 1.01 |
| 73 % | 52 → 51 % | 65 → 69 % | 0.80 → 1.16 |

Marks on already-there tumours in the main test pairs (first pass mark): 62 → 119. All tumours as targets: 87 → 88 % found.

## 7. What we learned

(1) Showing model B clean livers does not make it better at telling clean from not clean: the AUROC, which needs no pass mark, hardly moves. With a stricter pass mark the new model is quieter on clean livers, but it then misses more new tumours: a different balance, not a better model. (2) It got weaker at B's strength, telling new from old. Likely reason, not tested: the number of training steps is fixed, so each pair with old and new tumours is seen less often. (3) What the alarms on clean later scans are (validation pairs only, 22 clean and 15 gone, second pass mark; model B 106 alarms, new model 91): tiny, median 6–8 mm; 37 % of model B's and 29 % of the new model's are dark at the same place in the earlier scan too, most others are dark only in the later scan. CancerVerse outlines may be incomplete below 10 mm (authors, 22 Dec 2026), so some may be real tumours without an outline: to be checked by eye on validation pictures. (4) One training per model.

## 8. Next step

Model B of EXP-011b stays the reference for follow-ups. Before another training: the data lead looks at the false alarms on clean livers (validation pictures `val_clean_livers`), because unlabelled small tumours would change how this problem is measured. EXP-013 tries another way to judge small spots; EXP-014 asks whether some of these alarms are early tumours.

## 9. Files

- `make_dataset_513.py`, `prepare_012.sh`: added pairs → Dataset513 with model B's plans; validation release for the second pass mark
- `predict_clean_val.sh`: predictions on the clean validation pairs
- `equal_share.py`: both models at equal numbers of found tumours
- `evaluate_012.sh`: scores, comparison with model B, pictures
- Shared with EXP-011: `align_pairs.py`, `make_extra_tests.py`, `predict_extra.sh`, `evaluate_011b.sh`, `summarise_011b.py`, `merge_candidates.py`, `pair_pictures.py`
- Big files stay on the cluster: `outputs/experiments/EXP-012/`, `checkpoints/EXP-012/`

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
