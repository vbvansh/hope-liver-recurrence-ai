# EXP-012: Longitudinal: model B trained with clean scans added (tumour appears / gone / clean pairs)

| Field | Value |
|---|---|
| ID | EXP-012 |
| Owner | data-lead |
| Status | planned (code tested 2026-12-25) <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-25 / – |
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

–

## 7. What we learned

–

## 8. Next step

–

## 9. Files

- `make_dataset_513.py`, `prepare_012.sh`: added pairs → Dataset513 with model B's plans; validation release for the second pass mark
- `predict_clean_val.sh`: predictions on the clean validation pairs
- `evaluate_012.sh`: scores, comparison with model B, pictures
- Shared with EXP-011: `align_pairs.py`, `make_extra_tests.py`, `predict_extra.sh`, `evaluate_011b.sh`, `summarise_011b.py`, `merge_candidates.py`, `pair_pictures.py`
- Big files stay on the cluster: `outputs/experiments/EXP-012/`, `checkpoints/EXP-012/`

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
