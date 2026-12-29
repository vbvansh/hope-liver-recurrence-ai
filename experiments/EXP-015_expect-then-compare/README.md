# EXP-015: Expect, then compare: a small predictive model of the follow-up scan; surprise as a sign of a new tumour

| Field | Value |
|---|---|
| ID | EXP-015 |
| Owner | data-lead |
| Status | planned: small go / no-go test ready to run <!-- planned / running / done / failed / abandoned --> |
| Started / finished | 2026-12-29 / – |
| Parent experiment | EXP-013 (finder, stored spots, judge without own liver, joining with nnU-Net), EXP-011 (model B) |
| Data | CancerVerse v1 + v2 batches 1–3, portal-venous scan pairs: 1,177 training pairs (455 patients), 138 validation pairs + 60 clean ones (81 patients); EXP-013's stored files, no new data |
| Phases used | portal-venous on both dates |
| Split evaluated | validation only. **No test data in this experiment** |
| Code commit | see git log of this folder |

## 1. Question and hypothesis

Today's methods look at two scans and compare them. Does it help to first **expect** how a place should look on the later scan, and then compare the real scan with that expectation? A new tumour should be a surprise; vessels, old tumours, contrast timing and small shifts should not. This is the core idea of a world model (predict the next state, measure the error), here without actions, because CancerVerse has no treatment column.

Related work (short search, 29 Dec 2026, note `docs/notes/2026-12-29_beyond_nnunet_world_models.md`): the same principle for satellite images (ChangeJEPA, arXiv 2611.05570), latent prediction for anomalies in single images (MADJEPA, 2611.25194), world models of treated tumours (MeWM, 2506.02327). Known risk: predictive CT models tend to lose small lesions (2610.13237); therefore the prediction is made in brightness values at 1 mm, not in a compressed representation.

## 2. What changes compared with the parent

One extra input channel for EXP-013's judge. Main runs: the surprise. Control runs: the plain difference of the two scans in the same place. Everything else is the same in both, so the difference between them is what the **expectation** adds.

## 3. Setup

| Part | Value |
|---|---|
| Predictor (`expect.py --what P`) | small 3D U-Net; sees 48 mm around a place: the aligned earlier scan, the later scan with the middle 24 mm hidden, the days between the scans; predicts the hidden middle: expected brightness and uncertainty per voxel (Gaussian likelihood) |
| Trained on | places without a new tumour only: finder's spots on nothing, tumours that were already there, healthy places; at least 18 mm + its radius away from every new or unsure tumour; 8,000 steps of 96 places |
| Never seen the patient | three predictors, each without one third of the training patients: a judge's training patient always gets the surprise from the predictor that has not seen them; validation pairs get the mean of the three |
| Surprise | (real − expected) / uncertainty in the hidden cube |
| Judge | EXP-013's network without own liver, 12,000 steps, third channel = surprise (**expect**) or later − earlier scan (**compare**), three seeds each |
| Joining and scoring | EXP-013's `join.py` with model B's marks; shared scorer 1.4, strict view; pass marks from the validation pass-mark list |
| Extra control | a predictor that never sees the earlier scan: is it the patient's own history, or only the surroundings? |

The compare judges are also a repeated training of EXP-013's judge with one more channel; the data lead's hold on a second training of that judge (29 Dec) concerns the final method, not this control.

## 4. How to run

```
qsub -N hope_e15_smoke experiments/EXP-015_expect-then-compare/run.sh smoke
qsub -N hope_e15_P     -t 1-4 -hold_jid hope_e15_smoke experiments/EXP-015_expect-then-compare/run.sh P
qsub -N hope_e15_judge -t 1-7 -hold_jid hope_e15_P     experiments/EXP-015_expect-then-compare/run.sh judge
qsub -hold_jid hope_e15_judge experiments/EXP-015_expect-then-compare/evaluate_015.sh
```

## 5. Evaluation (written 2026-12-29, before any training)

| Item | Value |
|---|---|
| **Positive class (fixed team rule, 14 Dec 2026)** | new tumours, strict view (a mark on an already-there tumour is a false alarm); unsure ones neutral |
| Evaluation code | `evaluation/scorer.py` 1.4; intervals by bootstrap over patients |
| Lesion matching rule (fixed) | IoU ≥ 0.1, one-to-one |

| Question | Measure (validation) | Yes when |
|---|---|---|
| 1. Is a new tumour a surprise? | finder's spots, new tumours < 20 mm against spots on nothing: AUROC of the surprise alone | it is higher than (a) the plain difference and (b) the surprise without the earlier scan, both intervals above 0 |
| 2. Does the expectation add to the best method? | FROC mean, new tumours < 20 mm, 138 pairs, joined with model B: mean of the three expect judges − mean of the three compare judges | interval above 0 |

| Result | Next |
|---|---|
| 2 yes, and expect is not below EXP-013's helper (0.6925) | **go**: full model, then the test pairs once with everything fixed |
| 1 yes, 2 no | the surprise is real but the judge already knows it: no full model; use the predictor as pre-training (EXP-016) |
| 1 no | the idea does not work on these scans: stop, go to EXP-016 (own pre-training) |

Shown next to it: all sizes, sensitivity at one false alarm per pair, the 60 clean pairs with false alarms.
Known limits: portal-venous pairs only; alignment errors also surprise; the finder's spots limit what can be found; validation has been used for many decisions already, so only a later test can confirm.

## 6. Results

–

## 7. What we learned

–

## 8. Next step

–

## 9. Files

- `expect.py` predictor, judges, surprise alone; `run.sh` GPU jobs; `evaluate_015.sh`, `summarise_015.py` scores and the page with both rules
- Big files stay on the cluster: `checkpoints/EXP-015/`, `outputs/experiments/EXP-015/`, input `work/exp013/B/`

---
Before committing this card: no patient IDs, no private paths, user names or host names, no images or per-case tables.
