# EXP-006: nnU-Net ResEnc M with small-lesion-focused patch sampling

| Field | Value |
|---|---|
| ID | EXP-006 |
| Owner | data-lead |
| Status | done <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-07 / – |
| Parent experiment | EXP-001 |
| Data | Release v1.1 (843 patients, split 588 / 85 / 170), 1 × 1 × 1 mm grid <!-- say if resampled --> |
| Phases used | NC, AP, PVP, DP <!-- or PVP only, etc. --> |
| Split evaluated | validation + test |
| Code commit | <!-- git rev-parse --short HEAD --> |
| Job IDs | <!-- SGE job IDs or other cluster IDs --> |

## 1. Question and hypothesis

Does centring more training patches on small lesions raise small-lesion sensitivity? ResEnc L (EXP-002) suggests that where patches look matters. Details to be fixed after EXP-004 and agreed with the teammate (his detector already uses lesion-balanced sampling).

## 2. What changes compared with the parent

Patch sampling only (nnU-Net trainer subclass): patches centred on a lesion chosen per lesion, small lesions weighted more; everything else as EXP-001.

## 3. Setup

| Item | Value |
|---|---|
| Model / architecture | nnU-Net v2.8.1 ResEnc M plans of Dataset501 (as EXP-001), trainer `nnUNetTrainer_SmallLesionSampling` (this folder; subclass of `nnUNetTrainer`) |
| Input (phases, patch size, grid) | 4 channels NC, AP, PVP, DP (Dataset501, the EXP-001 preprocessed data); release 1 mm grid |
| Loss | nnU-Net default (Dice + cross entropy, deep supervision); ignore label 3 not trained on |
| Sampling / augmentation | **the one change:** a foreground patch (1 of 2 per batch, as nnU-Net) is centred on a random voxel of one lesion chosen uniformly among the case's lesions (labels 1 + 2, 26-connected), lesions < 20 mm in-plane counted twice; nnU-Net's default picks a random foreground voxel, so large lesions dominate. Lesion lists: `hope_lesion_locations/` (`lesion_locations.py`). Augmentation default |
| Training (epochs × iterations, batch, optimiser, learning rate) | 1,000 × 250, batch 2 (ResEnc M plans: patch 112 × 128 × 160), SGD Nesterov 0.99, poly learning rate from 0.01; fold 0 = official split (train 588, val 85) |
| Seeds | nnU-Net default (single run) |
| Hardware and time | 1 GPU with ≥ 40 GB (A6000 / A40 / L40S / RTX 6000 Ada / RTX 8000 / A100 / H100), 48 GB RAM; ~1 day on an A6000 |
| Config file | `nnUNetTrainer_SmallLesionSampling.py` (linked into `nnunetv2/training/nnUNetTrainer/variants/sampling/`) |

## 4. How to run

```bash
cd <project path>/hope-liver-recurrence-ai
ln -s $PWD/experiments/EXP-006_resenc-m-small-lesion-sampling/nnUNetTrainer_SmallLesionSampling.py <project path>/envs/totalseg/lib/python3.11/site-packages/nnunetv2/training/nnUNetTrainer/variants/sampling/   # once
qsub -N hope_exp006_smoke experiments/EXP-006_resenc-m-small-lesion-sampling/smoke.sh
qsub -N hope_exp006_prep experiments/EXP-006_resenc-m-small-lesion-sampling/prepare.sh
qsub -N hope_run_exp006 -hold_jid hope_exp006_smoke,hope_exp006_prep -l 'gpu=true,gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100' experiments/nnunet_run.sh EXP-006 nnUNetResEncUNetMPlans nnUNetTrainer_SmallLesionSampling 501
qsub -N hope_eval_exp006 -hold_jid hope_run_exp006 experiments/nnunet_evaluate.sh EXP-006 nnUNetResEncUNetMPlans nnUNetTrainer_SmallLesionSampling 501
```

Checked before the runs: `test_sampling.py` (made-up lesions: every lesion-centred patch on the chosen lesion; small : large chosen 1.93 : 1, expected 2) and `lesion_locations.py` on the smoke dataset (4 cases, 14 lesions, 8 < 20 mm). The trainer stops if the lesion lists are missing. The evaluation (pass marks on validation, scoring of validation and test, pictures) is `experiments/nnunet_evaluate.sh`, as for EXP-001 to EXP-003.

## 5. Evaluation

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 26 Nov 2026)** | **Lesion level: every lesion numbered in `lesion_instances.nii.gz`, i.e. malignant (class 1) and haemangioma (class 2), as released. Ignore regions (class 3) are neutral: a detection on them is neither a hit nor a false alarm. Patient level: malignant diagnosis vs others (haemangioma patients and controls are negatives).** <!-- If this experiment adds a "malignant only" line, label those numbers clearly. --> |
| Evaluation code and version | HOPE shared scorer `evaluation/scorer.py` 1.2 via `experiments/nnunet_evaluate.sh` (pass marks on validation: lesion best F1, patient ≥ 95 % sensitivity) |
| Lesion matching rule (fixed team rule, 26 Nov 2026) | A candidate hits a lesion when their 3D masks have IoU ≥ 0.1, matched one-to-one (extra candidates on a found lesion are false positives) |
| FROC points | 1/8, 1/4, 1/2, 1, 2, 4, 8 false positives per case |
| Size strata | < 20 mm (< 10 mm merged, Plan v2 rule), 20–29 mm, >= 30 mm |
| Ignore regions | class 3 never counted as true or false positive |

## 6. Results

### Re-scored with scorer 1.3 (14 Dec 2026: lesion targets = cancers only, haemangiomas neutral; patient level unchanged)

Pass marks chosen again on validation / cross-validation by the same rules; the scorer 1.2 tables are kept in `results/scorer1.2/`. The text further down describes the scorer 1.2 results.

| Run, set | FROC < 20 mm (1.2 → 1.3) | FROC all | AP | Patient AUROC | Found / targets (1.2 → 1.3) |
|---|---|---|---|---|---|
| EXP-006 validation | 0.724 → 0.780 | 0.866 → 0.886 | 0.856 → 0.870 | 0.998 → 0.998 | 109 / 127 → 96 / 109 |
| EXP-006 test | 0.731 → 0.707 | 0.855 → 0.844 | 0.845 → 0.829 | 0.980 → 0.980 | 242 / 296 → 207 / 257 |

Conclusions that changed:
- vs EXP-005: test McNemar < 20 mm p 0.035 -> 0.146 (not significant); validation McNemar all (8 vs 1, p 0.039) and validation AP (+0.071, p 0.049) now significant in favour of EXP-006


Scorer 1.2, pass marks from validation; full tables `results/{val,test}_summary.md`, numbers in `../tracker.csv`; pictures in `outputs/experiments/EXP-006/pictures/`.

## 7. What we learned

Small-lesion-focused sampling did not raise small-lesion detection: test < 20 mm FROC mean 0.731 vs 0.764 (EXP-001), at 1 FP 0.770 vs 0.782; validation 0.724 vs 0.752; more false alarms at the pass mark (32 vs 23 on test) but better patient AUROC (0.980 vs 0.968). Possible reason: more small-lesion patches raise small false alarms and hurt the ranking at few FP (the teammate fixed this with a second decoder).

Small-lesion-focused sampling changed nothing measurable. **Paired tests vs EXP-001** (`../comparisons/EXP-001_EXP-005_EXP-006/summary.md`). Test: FROC mean < 20 mm −0.033 (95 % CI −0.107 to +0.028, p 0.26), all lesions −0.003 (p 0.65), AP −0.007 (p 0.67), patient AUROC +0.012 (p 0.16); at the pass marks lesions found only by EXP-001 / only by EXP-006: < 20 mm 5 / 4 (p 1.0), all 7 / 8 (p 1.0); false alarms 32 vs 23. Validation: nothing significant. vs EXP-005 (test): EXP-006 finds more at its pass mark (< 20 mm 12 vs 3, p 0.035; all 25 vs 6, p 0.001) and ranks patients better (AUROC +0.047, p 0.018). Possible reason for no gain: nnU-Net already centres a third of its patches on lesions, and more small-lesion patches alone do not change how lesions are scored (the teammate needed a per-lesion loss and a second decoder).

## 8. Next step

Done 9 Dec (above). Next: EXP-007 (5-fold cross-validation, to decide between close models on ~300 small lesions instead of 30) and EXP-009 (phase roles: PVP finds, 4 phases decide); plan in the project notes of 9 Dec.

## 9. Files

<!-- Relative names only, never private paths. Big files stay on the cluster:
predictions -> outputs/experiments/EXP-006/, checkpoints -> checkpoints/EXP-006/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
