# HOPE shared scorer (evaluation)

> **Important:** every detection number in the HOPE MICCAI paper (FROC, sensitivity at fixed false positives, AP, patient AUROC, confidence intervals) must come from **this** scorer, with its fixed rules, for every model (ours, nnU-Net and the teammates' models). Numbers from any other script are not comparable. Any change to a rule = new scorer version, and every reported model is re-scored.

## What it does

A model only draws candidate blobs with confidence scores. The scorer marks them against the release truth, like the marking scheme of an exam:

1. reads the truth of each listed case from the release (`lesion_instances`, `lesion_label`, `lesions.csv` for sizes);
2. reads the model's candidates (one ID map per case on the release 1 mm grid + `scores.csv`);
3. matches candidates to lesions with the team rules below;
4. writes FROC by lesion size, sensitivity at 0.5 / 1 / 2 false positives per case, AP, patient AUROC, the operating point (recall / precision / F1 / Dice at one confidence threshold, since 1.1) and bootstrap 95 % intervals.

## Fixed rules (decided by the data lead, 26 Nov 2026)

| Rule | Value |
|---|---|
| Targets (lesion level) | **Since 1.3 (14 Dec 2026): malignant lesions only (class 1)** (`--positive 1`, the default). Before (1.0–1.2, rule of 26 Nov 2026): malignant (class 1) **and** haemangioma (class 2), as released (`--positive 1,2`) |
| Neutral | Ignore regions (class 3) and, since 1.3, haemangiomas (class 2): a candidate on them is neither a hit nor a false positive |
| Hit | Candidate and lesion masks overlap with **IoU ≥ 0.1**, matched **one-to-one** (greedy, highest score first); a candidate that only overlaps an already-found lesion is a false positive |
| Patient level | Positive = malignant diagnosis (haemangioma patients and controls negative). Score = the model's malignancy score per case from `patient_scores.csv` in the prediction folder (nnU-Net: highest malignant-class probability inside its candidates); without that file, the highest candidate score (1.0 behaviour, which also rises for haemangiomas) |
| Patient decision (since 1.2) | A patient is flagged as cancer when its patient score ≥ `--patient-threshold` (default 0.5): **sensitivity** = cancer patients flagged / cancer patients, **specificity** = no-cancer patients (haemangioma, controls) not flagged / no-cancer patients (Plan v2 headline). Two suggested thresholds are printed for the scored set: the best sensitivity + specificity, and the best specificity while flagging ≥ `--min-patient-sensitivity` (default 95 %) of cancer patients; **choose the rule and its threshold on validation only**, then score test / external sets with it |
| Operating point (since 1.1) | Candidates with score ≥ `--threshold` (default 0.5) = the model's answer: lesions found, false positives (per case), recall, precision, F1, recall < 20 mm, Dice (class-agnostic, ignore voxels left out: mean over cases with lesions, pooled, mean over found lesions). The best-F1 threshold of the scored set is printed: **choose the threshold on validation only**, then score test / external sets with `--threshold` set to it (Plan v2 "validation-frozen operating point") |
| FROC points | 1/8, 1/4, 1/2, 1, 2, 4, 8 false positives per case; FROC mean = mean of the 7 |
| Size strata | In-plane max diameter from `lesions.csv`: < 10, 10–19, 20–29, ≥ 30 mm; plus < 20 mm and all |
| Plan v2 "unverifiable" rule | Unmatched candidates < 10 mm (equivalent diameter) on MCT-LTDiag / LiTS: reported both with (excluded) and without (counted as false positives, the main result) |
| Grid | Release 1 mm grid; predictions made on another grid must be mapped back first |

## Documented choices (to confirm with the team's detector code or predictions when available)

1. A candidate is neutral when ≥ 50 % of its voxels lie in ignore regions, or its IoU with a touched ignore region is ≥ 0.1.
2. Candidates from probability maps (`candidates_from_nnunet.py`): connected components at 0.5 / 0.2 / 0.05 / 0.01 / 0.002 and ≥ 15 voxels (as in the team's detector report of 21 Nov 2026); a lower-level component touching an accepted candidate is dropped, so candidates never overlap; score = highest probability inside.

## Files

| File | What |
|---|---|
| `scorer.py` | The scorer (version 1.3, 2026-12-14: targets = class 1 by default; 1.2 counted haemangiomas as targets, 1.1 lacked patient sensitivity / specificity, 1.0 also the patient score file and the operating point) |
| `scorer.py` 1.4 (18 Dec 2026) | Optional `--background-classes 2`: those classes count as background, so a detection on them is a false positive (EXP-011b strict view: a tumour already present on the earlier scan flagged as new). Defaults unchanged; every 1.3 number stays valid |
| `compare.py --groups` | CSV case_id,group: the bootstrap resamples whole groups (EXP-011: all pairs of a patient together) |
| `rescore.py` | Re-scores saved experiment outputs after a rule change (pass marks chosen again on validation / cross-validation, earlier results moved to `scorer1.2/`); job `experiments/rescore_scorer13.sh` |
| `candidates_from_nnunet.py` | nnU-Net probability maps (`--npz`) → candidate maps + `scores.csv` + `patient_scores.csv` |
| `compare.py` | Paired comparison of experiments on the same patients (since 7 Dec 2026): bootstrap of the difference over patients (FROC < 20 mm, sensitivity < 20 mm at 1 FP, FROC all, AP, AUROC) + exact McNemar over lesions at each model's pass mark; uses the scorer's metric code, rules unchanged |
| `pictures.py` | One picture per found / missed / false-alarm item at the pass mark (green truth, red answer, yellow ignore) |
| `test_scorer.py` | Tests on made-up cases with hand-computed answers (statuses, FROC points and means in both modes, AP, AUROC, malignant-only targets, command line, candidate converter) |

## Usage

```bash
# candidates from nnU-Net validation probabilities
"$HOPE_PYTHON" -I evaluation/candidates_from_nnunet.py --npz-dir <fold_0/validation> --release <processed/v1> --out <cand_dir>
# score
"$HOPE_PYTHON" -I evaluation/scorer.py --release <processed/v1> --cases <processed/v1/splits/val.txt> \
    --pred <cand_dir> --out <out_dir> --bootstrap 1000
# tests (empty temporary folder)
"$HOPE_PYTHON" -I evaluation/test_scorer.py <empty folder>
```

Outputs: `metrics.csv` (one row = the tracker columns), `froc.csv`, `summary.md` (counts only), `settings.json`, and `lesions.csv` / `candidates.csv` (with case ids: keep out of git).

## Status

- 2026-11-27: written; all tests pass on made-up cases.
- 2026-11-30: version 1.1 (patient score from the malignant probability, operating point with recall / precision / F1 / Dice, best-F1 threshold); tests extended, all pass. Reason: EXP-001's patient AUROC (0.723) mixed up haemangioma patients with cancer patients (malignant vs controls 0.988, vs haemangioma 0.485).
- 2026-11-30: version 1.2 adds patient sensitivity / specificity at `--patient-threshold` and the best patient threshold (Plan v2 headline; EXP-001 showed AUROC 0.994 with specificity 13 / 19 at 0.5); tests extended, all pass.
- 2026-12-14: version 1.3: lesion-level targets = malignant only (class 1), haemangiomas neutral like ignore regions, patient level unchanged (team decision of 14 Dec 2026: haemangioma is benign; the teammate's evaluation and Plan v2 count malignant only). `--positive 1,2` reproduces 1.2. Tests extended (hand-computed 1.3 statuses, AP, operating point, Dice, command line), all pass. Every experiment re-scored with `rescore.py`.
- Next check: reproduce one number of the team's detector report from its saved predictions (e.g. nnU-Net, test, < 20 mm at 2 false positives per case = 0.713, with the same rules), once they are shared.
