# EXP-009: Phase roles: the PVP model finds, the 4-phase model judges (combining saved outputs, no training)

| Field | Value |
|---|---|
| ID | EXP-009 |
| Owner | data-lead |
| Status | done (9 Dec 2026) |
| Started / finished | 2026-12-09 / – |
| Parent experiment | EXP-005 |
| Data | Release v1.1 (843 patients, split 588 / 85 / 170), 1 × 1 × 1 mm grid <!-- say if resampled --> |
| Phases used | spotter: PVP only (EXP-005); judge: NC, AP, PVP, DP (EXP-001). Control: both 4 phases (EXP-001 spots, EXP-006 judges) |
| Split evaluated | validation (weight and pass marks chosen here) + test (once, with them) |
| Code commit | <!-- git rev-parse --short HEAD --> |
| Job IDs | <!-- SGE job IDs or other cluster IDs --> |

## 1. Question and hypothesis

EXP-005 (PVP only) finds small lesions as well as EXP-001 (4 phases) but ranks patients worse (test AUROC −0.036, p 0.013) and puts its real lesions ahead of false alarms less well (AP). Does letting each model do the job it is good at — the PVP model **finds** the spots, the 4-phase model **judges** them — keep the small-lesion finding and recover the judging, without any training? Expected: small-lesion FROC like EXP-005, AP and patient AUROC like EXP-001. Control: two 4-phase models in the same roles (EXP-001 spots, EXP-006 judges); if the phase-roles team beats the control, the gain comes from the phases' different jobs, not just from having two models.

## 2. What changes compared with the parent

One change vs EXP-005: each spot's confidence = (1 − w) × EXP-005's score + w × EXP-001's highest score on any of its candidates sharing a voxel with the spot (0 when EXP-001 has nothing there); patient score = EXP-001's. The spots themselves are EXP-005's, unchanged. Tool: `evaluation/fuse.py`.

## 3. Setup

| Item | Value |
|---|---|
| Model / architecture | none trained: saved candidates of EXP-005 (spotter) and EXP-001 (judge); control EXP-001 (spotter) + EXP-006 (judge) |
| Input (phases, patch size, grid) | candidate maps and scores on the release 1 mm grid (`outputs/experiments/<EXP>/candidates_{val,test}/`) |
| Loss | – |
| Sampling / augmentation | – |
| Training (epochs × iterations, batch, optimiser, learning rate) | – |
| Choice of the weight w (fixed 9 Dec, before the run) | w ∈ {0, 0.25, 0.5, 0.75, 1} on validation only; chosen = best mean of FROC mean < 20 mm and AP (all lesions); ties within 0.001 → smaller w (w = 0 = spotter alone, allowed) |
| Pass marks | chosen on validation with the chosen w (lesion best F1; patient best specificity at ≥ 95 % sensitivity), then used unchanged on test |
| Hardware and time | CPU, 8 GB, ~1.5–2 h (one job) |
| Run ids | EXP-009a (phase roles), EXP-009b (control) |

## 4. How to run

```bash
cd <project path>/hope-liver-recurrence-ai
qsub experiments/EXP-009_phase-roles-fusion/run.sh
```

Steps: weight sweep on validation → fuse validation + test with the chosen weight → pass marks on validation → score both (bootstrap 1000) → pictures → paired tests EXP-001 / EXP-005 / EXP-009a / EXP-009b (validation + test; `../comparisons/EXP-001_EXP-005_EXP-009a_EXP-009b/`). Tested 9 Dec on a 3-patient miniature copy.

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
| EXP-009a validation | 0.762 → 0.819 | 0.867 → 0.872 | 0.860 → 0.856 | 0.994 → 0.994 | 110 / 127 → 95 / 109 |
| EXP-009a test | 0.782 → 0.773 | 0.859 → 0.848 | 0.849 → 0.828 | 0.968 → 0.968 | 244 / 296 → 210 / 257 |
| EXP-009b validation | 0.757 → 0.764 | 0.873 → 0.881 | 0.865 → 0.869 | 0.998 → 0.998 | 106 / 127 → 93 / 109 |
| EXP-009b test | 0.750 → 0.727 | 0.854 → 0.848 | 0.849 → 0.838 | 0.980 → 0.980 | 234 / 296 → 201 / 257 |

Conclusions that changed:
- judge weight re-chosen on validation: unchanged (EXP-009a 0.75)
- EXP-009a vs EXP-005: AP now significantly higher on validation (+0.057, p 0.028) and test (+0.035, p 0.039); validation McNemar < 20 mm 6 vs 0 (p 0.031) -> 4 vs 0 (p 0.125) not significant; EXP-001 vs EXP-009b test all 7 vs 0 (p 0.016) -> 2 vs 1 (p 1.0)


Scorer 1.2; weight and pass marks chosen on validation, then test scored once. Tables: `results/EXP-009{a,b}_{val,test}_*`, weight choice `results/EXP-009{a,b}_weight_choice.md`, paired tests `../comparisons/EXP-001_EXP-005_EXP-009a_EXP-009b/summary.md`; pictures in `outputs/experiments/EXP-009{a,b}/pictures/`. Chosen weights: EXP-009a w = 0.75 (validation mean of FROC < 20 mm and AP 0.811 vs 0.791 for w = 0), EXP-009b w = 0.5. Pass marks (lesion / patient): EXP-009a 0.9602 / 0.9986, EXP-009b 0.9900 / 0.9994.

| Test (170 patients) | EXP-001 (4 phases) | EXP-005 (PVP only) | **EXP-009a (PVP finds, 4 phases judge)** | EXP-009b (control: two 4-phase models) |
|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.764 | 0.788 | **0.782** | 0.750 |
| Sensitivity < 20 mm at 0.5 / 1 / 2 FP | 0.770 / 0.782 / 0.805 | 0.816 / 0.816 / 0.839 | 0.770 / 0.816 / 0.839 | 0.736 / 0.793 / 0.805 |
| FROC mean, all lesions / AP | 0.859 / 0.852 | 0.862 / 0.834 | 0.859 / 0.849 | 0.854 / 0.849 |
| Patient AUROC | 0.968 | 0.933 | 0.968 | 0.980 |
| At the pass mark: found / false alarms | 241 / 23 | 223 / 16 | 244 / 28 | 234 / 24 |
| Patient sensitivity / specificity | 0.933 / 0.917 | 0.925 / 0.944 | 0.933 / 0.917 | 0.910 / 0.917 |

Paired tests (test): EXP-009a vs EXP-005 — FROC < 20 mm −0.007 (p 0.66), AP +0.014 (p 0.09), **AUROC +0.036 (CI +0.004 to +0.077, p 0.013)**, at the pass marks **< 20 mm 14 vs 1 (p 0.001), all 24 vs 3 (p < 0.001)**. EXP-009a vs EXP-001 — FROC < 20 mm +0.018 (CI −0.039 to +0.069, p 0.69), AP −0.003 (p 0.79), AUROC equal (same judge), pass marks < 20 mm 7 vs 4 (p 0.55), all 12 vs 9 (p 0.66). EXP-009a vs control EXP-009b — FROC < 20 mm +0.031 (p 0.37), pass marks < 20 mm 11 vs 3 (p 0.057), all 18 vs 8 (p 0.076). Validation: EXP-009a vs EXP-005 at the pass marks < 20 mm 6 vs 0 (p 0.031); nothing else significant.

## 7. What we learned

The team works as intended: the 4-phase judge repairs the PVP model's weak points (patient ranking back to 0.968, more lesions found at the pass mark) while keeping its small-lesion finding. But the result is **not better than the 4-phase model alone** (no significant difference on any measure), so on this data a second model adds cost without a proven gain. The phase-roles team does a little better than two 4-phase models together (borderline, p 0.06–0.08), a hint that the phases' different jobs matter, not proof. All choices rested on 30 small validation lesions.

## 8. Next step

Repeat the combination on the EXP-007 cross-validation predictions (673 patients, 308 small lesions; CPU only) before deciding whether "phase roles" becomes the method; keep EXP-001 (4 phases) as the baseline meanwhile.

## 9. Files

<!-- Relative names only, never private paths. Big files stay on the cluster:
predictions -> outputs/experiments/EXP-009/, checkpoints -> checkpoints/EXP-009/ (both under the project storage, not in git). -->

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
