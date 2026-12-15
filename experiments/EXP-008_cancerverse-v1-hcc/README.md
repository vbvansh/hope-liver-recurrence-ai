# EXP-008: Using CancerVerse v1 HCC (extra training data or external HCC test)

| Field | Value |
|---|---|
| ID | EXP-008 |
| Owner | data-lead |
| Status | done (11 Dec 2026) |
| Started / finished | 2026-12-07 / – |
| Parent experiment | EXP-005 (PVP only, ResEnc M) |
| Data | Release v1.1 PVP (Dataset502: train 588 / val 85 / test 170) + CancerVerse v1 HCC (`processed/cancerverse_v1`, built 9 Dec: 522 patients, split 365 / 53 / 104 by patient), 1 × 1 × 1 mm grid |
| Phases used | PVP only (CancerVerse: one phase per visit; training uses its portal-venous scans) |
| Split evaluated | our validation (85: pass marks) + our test (170) + CancerVerse v1 test patients (outside HCC test, never tuned on) |
| Code commit | <!-- git rev-parse --short HEAD --> |
| Job IDs | <!-- SGE job IDs or other cluster IDs --> |

## 1. Question and hypothesis

Two runs (decided 10 Dec 2026, data lead):
- **EXP-008a — outside HCC test (no training):** how well does the PVP-only model (EXP-005), with its pass marks from our validation set, find HCC tumours on CancerVerse, a different source (US, many scanners, follow-up scans)? A PVP-only model is needed because CancerVerse has one phase per visit.
- **EXP-008b — more training data:** does adding the CancerVerse training patients' outlined portal-venous scans (473 scans of 239 patients; 2,075 tumour appearances, 1,447 < 20 mm) to EXP-005's training help small-lesion detection on our test set and on CancerVerse? Expected: better on CancerVerse; on our own test unclear (different source, HCC only, outlines may miss tumours).

## 2. What changes compared with the parent

EXP-008a: test data only (CancerVerse v1 test patients), model and pass marks of EXP-005 unchanged.
EXP-008b: training data only: Dataset503 = Dataset502 + the CancerVerse training scans; **same plans as EXP-005** (copied with `nnUNetv2_move_plans_between_datasets`: same patch, network, spacing, intensity normalisation), same trainer and epochs; validation = the official 85 (pass marks chosen there, as for EXP-005). CancerVerse validation and test patients are never trained on.

## 3. Setup

| Item | Value |
|---|---|
| Model / architecture | nnU-Net v2.8.1 ResEnc M (`nnUNetResEncUNetMPlans`, `nnUNetTrainer`), as EXP-005 |
| Input (phases, patch size, grid) | 1 channel (PVP; CancerVerse portal-venous scans), patch 112 × 128 × 160, release 1 mm grid |
| Training data (EXP-008b) | 1,061 cases = our 588 training patients + 473 CancerVerse training scans (labels: 1 tumour, 3 ignore = fragments and reviewed outlines); validation 85 |
| Training (epochs × iterations, batch, optimiser, learning rate) | 1,000 × 250, batch 2, SGD Nesterov 0.99, poly from 0.01 (as EXP-005); about 45 % of sampled training cases are CancerVerse scans (nnU-Net samples cases uniformly) |
| CancerVerse test sets | main **first_pv**: each test patient's first outlined portal-venous scan (68 scans of 68 patients; 256 tumours, 175 < 20 mm); also pv_all (113 scans, 486 tumours, 332 < 20 mm; follow-up scans, intervals approximate), arterial_late 71, arterial_early 29, non-contrast 11 scans (the PVP model never saw these phases) |
| Hardware and time | prepare (CPU, ~1–2 h) → training 1 GPU ~16–24 h + internal validation / test prediction → evaluation (CPU ~30 min) → CancerVerse prediction (1 GPU, ~30–60 min) → CancerVerse evaluation (CPU ~30 min); EXP-008a only the last two |
| Files | `make_inputs.py` (links + split, run 10 Dec), `prepare_503.sh`, `predict_cancerverse.sh`, `evaluate_cancerverse.sh` |

## 4. How to run

```bash
cd <project path>/hope-liver-recurrence-ai
# EXP-008a
qsub -N hope_cvpred_008a experiments/EXP-008_cancerverse-v1-hcc/predict_cancerverse.sh EXP-008a 502 EXP-005
qsub -N hope_cveval_008a -hold_jid hope_cvpred_008a experiments/EXP-008_cancerverse-v1-hcc/evaluate_cancerverse.sh EXP-008a EXP-005
# EXP-008b
qsub experiments/EXP-008_cancerverse-v1-hcc/prepare_503.sh
qsub -N hope_run_008b -hold_jid hope_prep503 -l 'gpu=true,gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100' experiments/nnunet_run.sh EXP-008b nnUNetResEncUNetMPlans nnUNetTrainer 503
qsub -N hope_eval_008b -hold_jid hope_run_008b experiments/nnunet_evaluate.sh EXP-008b nnUNetResEncUNetMPlans nnUNetTrainer 503
qsub -N hope_cvpred_008b -hold_jid hope_eval_008b experiments/EXP-008_cancerverse-v1-hcc/predict_cancerverse.sh EXP-008b 503 EXP-008b
qsub -N hope_cveval_008b -hold_jid hope_cvpred_008b experiments/EXP-008_cancerverse-v1-hcc/evaluate_cancerverse.sh EXP-008b EXP-008b
# paired tests
qsub -N hope_cmp_008_int -hold_jid hope_eval_008b experiments/nnunet_compare.sh EXP-005 EXP-008b
qsub -N hope_cmp_008_cv -hold_jid hope_cveval_008a,hope_cveval_008b experiments/nnunet_compare.sh --cancerverse EXP-008a EXP-008b
```

Tested 10 Dec: `make_inputs.py` on a scratch copy (1,146 training cases, 85 validation = official, 0 broken links, rerun identical); `prepare_503.sh` on a 4-case miniature (plans identical to Dataset502 except the name, 4 / 4 preprocessed, 1.9 GB); the CancerVerse scoring path on fake predictions (found / false alarm counted right, no-negative patient AUROC handled, pictures); the guards stop jobs whose inputs are missing.

## 5. Evaluation

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 26 Nov 2026)** | **Lesion level: every lesion numbered in `lesion_instances.nii.gz`, i.e. malignant (class 1) and haemangioma (class 2), as released. Ignore regions (class 3) are neutral: a detection on them is neither a hit nor a false alarm. Patient level: malignant diagnosis vs others (haemangioma patients and controls are negatives).** <!-- If this experiment adds a "malignant only" line, label those numbers clearly. --> |
| Evaluation code and version | |
| Lesion matching rule (fixed team rule, 26 Nov 2026) | A candidate hits a lesion when their 3D masks have IoU ≥ 0.1, matched one-to-one (extra candidates on a found lesion are false positives) |
| FROC points | 1/8, 1/4, 1/2, 1, 2, 4, 8 false positives per case |
| Size strata | < 20 mm (< 10 mm merged, Plan v2 rule), 20–29 mm, >= 30 mm |
| Ignore regions | class 3 never counted as true or false positive |

## 6. Results

### Re-scored with scorer 1.3 (14 Dec 2026: lesion targets = cancers only, haemangiomas neutral; patient level unchanged)

Pass marks chosen again on validation / cross-validation by the same rules; the scorer 1.2 tables are kept in `results/scorer1.2/`. The text further down describes the scorer 1.2 results.

| Run, set | FROC < 20 mm (1.2 → 1.3) | FROC all | AP | Patient AUROC | Found / targets (1.2 → 1.3) |
|---|---|---|---|---|---|
| EXP-008b validation | 0.652 → 0.670 | 0.783 → 0.775 | 0.757 → 0.700 | 0.923 → 0.923 | 102 / 127 → 89 / 109 |
| EXP-008b test | 0.685 → 0.696 | 0.799 → 0.790 | 0.777 → 0.739 | 0.906 → 0.906 | 237 / 296 → 204 / 257 |

Conclusions that changed:
- EXP-005 vs EXP-008b (inside data): validation FROC < 20 mm -0.137 (p 0.031) now significant; test AP -0.053 (p 0.003 -> 0.073) and test sensitivity < 20 mm at 1 FP (p 0.028 -> 0.121) no longer significant; test FROC < 20 mm 0.782 -> 0.696
- CancerVerse test (EXP-008a / 008b): identical numbers (CancerVerse has no haemangioma class)


**EXP-008a (done 10 Dec): EXP-005 (PVP only) on the CancerVerse v1 test patients, pass marks of EXP-005 (lesion 0.9967, patient 0.9957), never tuned on CancerVerse.** Tables `results/EXP-008a_cvtest*`.

| CancerVerse test set | Scans | Tumours (< 20 mm) | FROC mean < 20 mm | FROC mean all | AP | At the pass mark: found / false alarms | Scans flagged as cancer |
|---|---|---|---|---|---|---|---|
| **Main: first outlined portal-venous scan per patient** | 68 | 256 (175) | **0.146** | **0.325** | 0.320 | 58 / 5 (recall 0.227, precision 0.921) | 51 / 68 |
| All portal-venous scans | 113 | 486 | 0.144 | 0.307 | 0.309 | recall 0.212 | 89 / 113 |
| Late arterial | 71 | 280 | 0.253 | 0.372 | 0.379 | recall 0.236 | 52 / 71 |
| Early arterial | 29 | 147 | 0.150 | 0.254 | 0.248 | recall 0.150 | 15 / 29 |
| Non-contrast | 11 | 16 | 0.0 | 0.295 | 0.266 | recall 0.188 | 4 / 11 |

Main set by size (FROC mean): < 10 mm 0.053 (n = 113), 10–19 mm 0.316 (62), 20–29 mm 0.567 (32), ≥ 30 mm 0.808 (49). Our internal test (EXP-005): < 20 mm 0.788, all 0.862.

**Checks of the low result (11 Dec, numbers only, main set):** outlines line up with the images (median 100 % of each tumour inside the automatic liver + 5 mm, 96 % of tumours ≥ 80 % inside; tumours differ from the surrounding liver by a median −32 HU, ≥ 10 HU in 95 %), so no processing fault. Of 256 tumours (any score): 103 matched (IoU ≥ 0.1), 88 touched by a candidate but below the 0.1 overlap (mostly < 10 mm), 65 not touched (mostly < 10 mm). 1,168 candidates touch no tumour, 1,027 of them mostly outside the liver (at the pass mark only 5 false alarms remain).

**EXP-008b (done 11 Dec): PVP model trained on our 588 + 473 CancerVerse training scans (Dataset503, EXP-005's plans); pass marks from our validation: lesion 0.9926, patient 0.9936.** Tables `results/EXP-008b_*`.

| | EXP-005 (our data only) | **EXP-008b (+ CancerVerse)** | Paired difference (p) |
|---|---|---|---|
| Our test: FROC < 20 mm / all / AP | 0.788 / 0.862 / 0.834 | 0.685 / 0.799 / 0.777 | −0.103 (< 0.001) / −0.062 (< 0.001) / −0.057 (0.003) |
| Our test: AUROC; found / false alarms at the pass mark | 0.933; 223 / 16 | 0.906; 237 / 52 | AUROC −0.026 (0.32); found 19 vs 5 (p 0.007) |
| Our validation: FROC < 20 mm / all | 0.752 / 0.867 | 0.652 / 0.783 | −0.100 (0.13) / −0.084 (0.014) |
| CancerVerse main (68 scans, 256 tumours): FROC < 20 mm / all / AP | 0.146 / 0.325 / 0.320 (EXP-008a) | **0.444 / 0.551 / 0.582** | +0.299 / +0.225 / +0.262 (all < 0.001) |
| CancerVerse main: found / false alarms at the pass mark | 58 / 5 | 137 / 39 | found 79 vs 0 (p < 0.001) |
| CancerVerse all PVP (113) / late arterial (71) / early arterial (29) / non-contrast (11): FROC all | 0.307 / 0.372 / 0.254 / 0.295 | 0.622 / 0.612 / 0.312 / 0.768 | |

## 7. What we learned

(EXP-008b) Training with CancerVerse closes much of the outside gap (CancerVerse all-lesion FROC 0.33 → 0.55, small 0.15 → 0.44) but costs performance on our own data (test small FROC 0.79 → 0.69, all 0.86 → 0.80, three times the false alarms at the pass mark). Mixing two sources with different annotation habits (CancerVerse outlines many tumours < 10 mm and follow-up livers; MCT-LTDiag leaves < 10 mm out) in a 55 : 45 ratio pulls the model towards CancerVerse. How to get the outside gain without the inside loss is an open method question (sampling ratio, fine-tuning order, source-aware training).

(EXP-008a) The PVP model does not transfer well to CancerVerse: large tumours are still found (≥ 30 mm FROC 0.81), but small ones mostly not. Reasons, from the numbers: (1) 113 of the 175 small tumours are < 10 mm, a size our training data has almost none of (MCT-LTDiag < 10 mm are ignore, PLC-CECT has 1); (2) a different source (other hospitals and scanners, follow-up and treated livers), so the model's scores drop and our strict pass mark (0.9967, chosen on our validation) keeps only 23 % of tumours; (3) near-misses: 88 tumours are touched but overlap less than the 10 % rule; (4) many low-score false alarms outside the liver. EXP-008b (training with CancerVerse scans) tests whether the gap closes.

## 8. Next step

Source-aware training on Dataset503 (keep the CancerVerse gain, avoid the internal loss); CancerVerse's follow-up structure for a prior-scan (two time points) experiment.

## 9. Files

<!-- Relative names only, never private paths. Big files stay on the cluster:
predictions -> outputs/experiments/EXP-008/, checkpoints -> checkpoints/EXP-008/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
