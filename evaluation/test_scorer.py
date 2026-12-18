#!/usr/bin/env python3
"""Tests for the shared scorer and the nnU-Net candidate converter, on made-up cases with hand-computed answers.

What: builds a tiny fake release (2 cases on a 40^3 grid: an MCT-LTDiag HCC case with a malignant lesion, a
haemangioma and an ignore region; a PLC-CECT control without lesions) plus candidate maps, then checks every
status (hit, duplicate, near-miss below IoU 0.1, neutral on an ignore region, false positive, unverifiable), the
FROC points, FROC means, AP and patient AUROC against values worked out by hand, in both modes and with
targets = malignant only; since 1.1 also the operating point (recall / precision / F1 / Dice at 0.5), the best-F1
threshold and the patient_scores.csv input; since 1.2 patient sensitivity / specificity and the best patient
threshold; since 1.3 (14 Dec 2026) the default targets = malignant only (haemangioma neutral), checked by hand
in memory and on the command line, with --positive 1,2 still reproducing the 1.2 numbers. Also runs the command-line
scorer end to end and checks
candidates_from_nnunet (candidates, patient score, resume).

Usage: python -I evaluation/test_scorer.py <empty temporary folder>   (prints PASS / raises on failure)
"""
import csv
import os
import subprocess
import sys

import numpy as np
import SimpleITK as sitk

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import candidates_from_nnunet as C  # noqa: E402
import scorer as S  # noqa: E402

N = 40


def cube(a, z0, z1, y0, y1, x0, x1, v):
    a[z0:z1, y0:y1, x0:x1] = v


def write(arr, path):
    img = sitk.GetImageFromArray(arr)
    img.SetSpacing((1.0, 1.0, 1.0))
    sitk.WriteImage(img, path, True)


def build(tmp):
    rel = os.path.join(tmp, "release")
    pred = os.path.join(tmp, "pred")
    os.makedirs(pred)
    # case A: MCT-LTDiag, HCC
    inst = np.zeros((N, N, N), np.uint16)
    lab = np.zeros((N, N, N), np.uint8)
    cube(inst, 5, 13, 5, 13, 5, 13, 1); cube(lab, 5, 13, 5, 13, 5, 13, 1)        # L1 malignant, 512 voxels
    cube(inst, 25, 31, 25, 31, 25, 31, 2); cube(lab, 25, 31, 25, 31, 25, 31, 2)  # L2 haemangioma, 216 voxels
    cube(lab, 5, 10, 25, 30, 25, 30, 3)                                          # ignore region
    cand = np.zeros((N, N, N), np.uint16)
    cube(cand, 5, 13, 5, 13, 5, 9, 1)      # c1: half of L1 (IoU 0.5), 0.9 -> TP
    cube(cand, 5, 10, 25, 30, 25, 30, 2)   # c2: on the ignore region, 0.8 -> neutral
    cube(cand, 30, 34, 5, 9, 5, 9, 3)      # c3: background, 64 voxels, 0.7 -> FP (unverifiable: < 10 mm, MCT)
    cube(cand, 5, 13, 5, 13, 9, 13, 4)     # c4: other half of L1, 0.6 -> FP_duplicate (stays FP)
    cube(cand, 29, 35, 29, 35, 29, 35, 5)  # c5: touches L2 with IoU 8/424 = 0.019, 0.65 -> FP (unverifiable)
    cube(cand, 25, 31, 25, 31, 25, 29, 7)  # c7: 2/3 of L2 (IoU 0.667), 0.3 -> TP
    # c5 and c7 must not overlap: c5 covers z,y,x 29..34 and c7 x 25..28 -> disjoint
    sa = {1: 0.9, 2: 0.8, 3: 0.7, 4: 0.6, 5: 0.65, 7: 0.3}
    # case B: PLC-CECT control
    instB = np.zeros((N, N, N), np.uint16)
    labB = np.zeros((N, N, N), np.uint8)
    candB = np.zeros((N, N, N), np.uint16)
    cube(candB, 10, 20, 10, 20, 10, 20, 1)  # 1000 voxels, 0.5 -> FP (PLC: never unverifiable)
    sb = {1: 0.5}
    for cid, i, l in (("MCT-LTDiag_A", inst, lab), ("PLC-CECT_B", instB, labB)):
        d = os.path.join(rel, "cases", cid)
        os.makedirs(d)
        write(i, os.path.join(d, "lesion_instances.nii.gz"))
        write(l, os.path.join(d, "lesion_label.nii.gz"))
        write(np.zeros((N, N, N), np.int16), os.path.join(d, "image_pvp.nii.gz"))
    write(cand, os.path.join(pred, "MCT-LTDiag_A_candidates.nii.gz"))
    write(candB, os.path.join(pred, "PLC-CECT_B_candidates.nii.gz"))
    with open(os.path.join(pred, "scores.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "candidate_id", "score"])
        for k, v in sa.items():
            w.writerow(["MCT-LTDiag_A", k, v])
        for k, v in sb.items():
            w.writerow(["PLC-CECT_B", k, v])
    with open(os.path.join(rel, "lesions.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "lesion_id", "class", "inplane_max_diameter_mm", "in_release"])
        w.writerow(["MCT-LTDiag_A", 1, 1, 15.0, "True"])
        w.writerow(["MCT-LTDiag_A", 2, 2, 8.0, "True"])
    with open(os.path.join(rel, "manifest.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "dataset", "diagnosis"])
        w.writerow(["MCT-LTDiag_A", "MCT-LTDiag", "HCC"])
        w.writerow(["PLC-CECT_B", "PLC-CECT", "CN"])
    with open(os.path.join(tmp, "cases.txt"), "w") as f:
        f.write("MCT-LTDiag_A\nPLC-CECT_B\n")
    return rel, pred, (inst, lab, cand, sa), (instB, labB, candB, sb)


def close(a, b, tol=1e-4):
    assert abs(a - b) < tol, (a, b)


def case_data(A, B, positive):
    out = []
    for (inst, lab, cand, sc), ds, diag, size in ((A, "MCT-LTDiag", "HCC", {1: 15.0, 2: 8.0}), (B, "PLC-CECT", "CN", {})):
        lrows, crows, _ = S.match_case(inst, lab, cand.astype(np.int64), sc, positive, 0.1, ds, True)
        out.append({"lesions": [(S.stratum(size[r["lesion"]]), r["score"] if r["score"] != "" else None) for r in lrows],
                    "cands": [(r["score"], r["status"]) for r in crows],
                    "patient": (max([r["score"] for r in crows], default=0.0), diag not in S.NEGATIVE_DIAGNOSES),
                    "hits": [(r["score"], r["iou"]) for r in crows if r["status"] == "TP"],
                    "dice": S.dice_stats(inst, lab, cand.astype(np.int64), sc, [r["lesion"] for r in lrows],
                                         positive, 0.5)})
    return out


def main():
    tmp = sys.argv[1]
    os.makedirs(tmp, exist_ok=True)
    assert not os.listdir(tmp), "give an empty folder"
    rel, pred, A, B = build(tmp)

    # statuses
    _, crows, _ = S.match_case(A[0], A[1], A[2].astype(np.int64), A[3], {1, 2}, 0.1, "MCT-LTDiag", True)
    st = {r["candidate"]: r["status"] for r in crows}
    assert st == {1: "TP", 2: "neutral", 3: "unverifiable", 4: "FP_duplicate", 5: "unverifiable", 7: "TP"}, st

    # metrics, targets = classes 1 + 2
    m = S.metrics(case_data(A, B, {1, 2}))
    f = m["main"]["froc"]
    assert [f["all"][r] for r in S.FP_RATES] == [0.5, 0.5, 0.5, 0.5, 1.0, 1.0, 1.0], f["all"]
    close(f["all"]["froc_mean"], 5 / 7); close(f["<20"]["froc_mean"], 5 / 7)
    close(f["10-19"]["froc_mean"], 1.0); close(f["<10"]["froc_mean"], 3 / 7)
    close(m["main"]["ap"], 0.5 + (2 / 6) * 0.5)
    fu = m["unverifiable"]["froc"]
    assert [fu["all"][r] for r in S.FP_RATES] == [0.5, 0.5, 0.5, 1.0, 1.0, 1.0, 1.0], fu["all"]
    close(fu["all"]["froc_mean"], 5.5 / 7)
    close(m["unverifiable"]["ap"], 0.5 + (2 / 4) * 0.5)
    close(m["auroc"], 1.0)

    # operating point at 0.5 (by hand): found L1 only (L2's hit c7 scores 0.3); false positives c3, c4, c5 (case A)
    # + c1 (case B) = 4; Dice case A: answer c1 256 + c3 64 + c4 256 + c5 216 = 792 voxels (c2 lies in the ignore
    # region, left out), targets 512 + 216 = 728, overlap 256 + 256 + 8 = 520 -> 1040 / 1520; case B has no target
    # (not in the case mean) but its 1000 answer voxels enter the pooled Dice -> 1040 / 2520; found lesion c1 IoU 0.5
    o = S.metrics(case_data(A, B, {1, 2}), thr=0.5)["op"]
    assert (o["found"], o["lesions"], o["fp"]) == (1, 2, 4), o
    close(o["recall"], 0.5); close(o["precision"], 0.2); close(o["f1"], 2 * 0.5 * 0.2 / 0.7)
    close(o["fp_per_case"], 2.0); close(o["recall_lt20"], 0.5)
    close(o["dice_case_mean"], 1040 / 1520); close(o["dice_pooled"], 1040 / 2520); close(o["dice_found_mean"], 2 / 3)
    # best F1 over the candidate scores (neutral c2 left out): 0.9 -> recall 0.5, precision 1 -> F1 2/3
    bt, bf = S.best_f1_threshold(case_data(A, B, {1, 2}))
    close(bt, 0.9); close(bf, 2 / 3)

    # patient decision (1.2): patient scores without patient_scores.csv = highest candidate score: A (cancer) 0.9,
    # B (control) 0.5. At 0.5 both are flagged -> sensitivity 1, specificity 0; at 0.6 only A -> 1 and 1.
    pp = S.metrics(case_data(A, B, {1, 2}), thr=0.5, pthr=0.5)["patient"]
    assert (pp["positives"], pp["negatives"], pp["flagged_positives"], pp["cleared_negatives"]) == (1, 1, 1, 0), pp
    close(pp["sensitivity"], 1.0); close(pp["specificity"], 0.0)
    pp = S.metrics(case_data(A, B, {1, 2}), thr=0.5, pthr=0.6)["patient"]
    close(pp["sensitivity"], 1.0); close(pp["specificity"], 1.0)
    bp, bj = S.best_patient_threshold(case_data(A, B, {1, 2}))     # 0.5 -> J 0, 0.9 -> J 1
    close(bp, 0.9); close(bj, 1.0)
    close(S.patient_threshold_for_sensitivity(case_data(A, B, {1, 2}), 0.95), 0.9)   # 0.9 still flags A

    # targets = malignant only: the haemangioma and its candidate become neutral
    m1 = S.metrics(case_data(A, B, {1}))
    assert m1["main"]["froc"]["all"]["lesions"] == 1
    close(m1["main"]["froc"]["all"]["froc_mean"], 1.0)
    # 1.3 rule (default targets = class 1), by hand: c7 lies wholly inside the haemangioma -> neutral; c5 touches it
    # with 8 of 216 voxels (3.7 %, IoU 8 / 424 = 0.019) -> still a false positive (unverifiable on MCT, < 10 mm)
    _, crows1, _ = S.match_case(A[0], A[1], A[2].astype(np.int64), A[3], {1}, 0.1, "MCT-LTDiag", True)
    st1 = {r["candidate"]: r["status"] for r in crows1}
    assert st1 == {1: "TP", 2: "neutral", 3: "unverifiable", 4: "FP_duplicate", 5: "unverifiable", 7: "neutral"}, st1
    close(m1["main"]["ap"], 1.0)                      # the one target is ranked first
    # operating point 0.5: found L1 (1 / 1); false positives c3, c4, c5 (A) + c1 (B) = 4 -> precision 0.2, F1 1/3;
    # Dice case A: answer c1 256 + c3 64 + c4 256 + c5 216 - 8 (inside the now-neutral haemangioma) = 784 voxels,
    # target L1 512, overlap 512 -> 1024 / 1296; pooled with case B's 1000 answer voxels -> 1024 / 2296
    o1 = S.metrics(case_data(A, B, {1}), thr=0.5)["op"]
    assert (o1["found"], o1["lesions"], o1["fp"]) == (1, 1, 4), o1
    close(o1["recall"], 1.0); close(o1["precision"], 0.2); close(o1["f1"], 1 / 3)
    close(o1["dice_case_mean"], 1024 / 1296); close(o1["dice_pooled"], 1024 / 2296); close(o1["dice_found_mean"], 2 / 3)
    bt1, bf1 = S.best_f1_threshold(case_data(A, B, {1}))
    close(bt1, 0.9); close(bf1, 1.0)

    # AUROC with ties and one class
    close(S.auroc([0.2, 0.2, 0.9], [False, True, True]), 0.75)
    assert S.auroc([0.1, 0.2], [True, True]) != S.auroc([0.1, 0.2], [True, True])  # NaN

    # command line, end to end
    # (1) the 26 Nov rule (--positive 1,2) still gives the 1.2 numbers
    out = os.path.join(tmp, "out")
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "scorer.py"), "--release", rel, "--cases",
                        os.path.join(tmp, "cases.txt"), "--pred", pred, "--out", out, "--bootstrap", "50",
                        "--positive", "1,2"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    with open(os.path.join(out, "metrics.csv")) as fh:
        row = next(csv.DictReader(fh))
    close(float(row["val_froc_mean_all"]), round(5 / 7, 4)); close(float(row["val_patient_auroc"]), 1.0)
    close(float(row["val_f1_at_thr"]), round(2 * 0.5 * 0.2 / 0.7, 4)); close(float(row["val_dice_case_mean"]),
                                                                          round(1040 / 1520, 4))
    import json
    assert json.load(open(os.path.join(out, "settings.json")))["patient_score"].startswith("highest candidate")
    # (2) the default since 1.3 = malignant only, haemangioma neutral (values by hand above)
    out13 = os.path.join(tmp, "out13")
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "scorer.py"), "--release", rel, "--cases",
                        os.path.join(tmp, "cases.txt"), "--pred", pred, "--out", out13, "--bootstrap", "20"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    with open(os.path.join(out13, "metrics.csv")) as fh:
        row13 = next(csv.DictReader(fh))
    close(float(row13["val_froc_mean_all"]), 1.0); close(float(row13["val_ap_all"]), 1.0)
    close(float(row13["val_f1_at_thr"]), round(1 / 3, 4)); close(float(row13["val_dice_case_mean"]), round(1024 / 1296, 4))
    st13 = json.load(open(os.path.join(out13, "settings.json")))
    assert st13["positive"] == [1] and st13["scorer_version"][:3] in ("1.3", "1.4"), st13
    with open(os.path.join(out13, "lesions.csv")) as fh:
        assert [r2["class"] for r2 in csv.DictReader(fh)] == ["1"]                 # the haemangioma is not a target
    with open(os.path.join(out13, "candidates.csv")) as fh:
        assert sum(r2["status"] == "neutral" for r2 in csv.DictReader(fh)) == 2     # c2 (ignore) + c7 (haemangioma)
    assert "neutral: ignore regions + class 2" in open(os.path.join(out13, "summary.md")).read()
    # (3) 1.4 option --background-classes 2 (EXP-011b strict): the haemangioma becomes background, so c7 (wholly on it)
    # is no longer neutral but a false positive (unverifiable: 144 voxels, < 10 mm, MCT) and c5's 8 voxels in it count
    # in the Dice: answer 256 + 64 + 256 + 216 = 792, target 512, overlap 512 -> 1024 / 1304
    out14 = os.path.join(tmp, "out14")
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "scorer.py"), "--release", rel, "--cases",
                        os.path.join(tmp, "cases.txt"), "--pred", pred, "--out", out14, "--bootstrap", "10",
                        "--background-classes", "2"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    with open(os.path.join(out14, "candidates.csv")) as fh:
        st14 = {(r2["case_id"], r2["candidate"]): r2["status"] for r2 in csv.DictReader(fh)}
    assert st14[("MCT-LTDiag_A", "7")] == "unverifiable" and sum(v == "neutral" for v in st14.values()) == 1, st14
    with open(os.path.join(out14, "metrics.csv")) as fh:
        close(float(next(csv.DictReader(fh))["val_dice_case_mean"]), round(1024 / 1304, 4))
    assert json.load(open(os.path.join(out14, "settings.json")))["background_classes"] == [2]
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "scorer.py"), "--release", rel, "--cases",
                        os.path.join(tmp, "cases.txt"), "--pred", pred, "--out", out14 + "x", "--positive", "1,2",
                        "--background-classes", "2"], capture_output=True, text=True)
    assert r.returncode != 0                                                    # a class cannot be target and background
    # with the model's own patient scores (case A 0.2 < control 0.4) the AUROC must follow them: 0.0
    with open(os.path.join(pred, "patient_scores.csv"), "w", newline="") as fh:
        fh.write("case_id,score\nMCT-LTDiag_A,0.2\nPLC-CECT_B,0.4\n")
    out2 = os.path.join(tmp, "out2")
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "scorer.py"), "--release", rel, "--cases",
                        os.path.join(tmp, "cases.txt"), "--pred", pred, "--out", out2, "--bootstrap", "20",
                        "--positive", "1,2"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    with open(os.path.join(out2, "metrics.csv")) as fh:
        row2 = next(csv.DictReader(fh))
    close(float(row2["val_patient_auroc"]), 0.0)
    # at the default patient threshold 0.5: A (0.2) not flagged -> sensitivity 0; B (0.4) not flagged -> specificity 1;
    # best patient threshold: 0.2 -> J 1 + 0 - 1 = 0, 0.4 -> J 0 + 0 - 1 = -1 -> 0.2
    close(float(row2["val_patient_sensitivity"]), 0.0); close(float(row2["val_patient_specificity"]), 1.0)
    st2 = json.load(open(os.path.join(out2, "settings.json")))
    close(st2["best_patient_threshold"], 0.2)
    close(st2["patient_threshold_for_min_sensitivity"], 0.2)   # 0.4 misses A (sensitivity 0); 0.2 flags it

    # candidate converter: core 0.9 with a 0.05 halo (nested -> one candidate), a 0.03 blob, a tiny 5-voxel blob
    prob = np.zeros((N, N, N), np.float32)
    cube(prob, 4, 12, 4, 12, 4, 12, 0.06); cube(prob, 6, 9, 6, 9, 6, 9, 0.9)   # 27-voxel core, 512-voxel halo
    cube(prob, 25, 29, 25, 29, 25, 27, 0.03)                                   # 32 voxels, only >= 0.01
    prob[35, 35, 30:35] = 0.9                                                  # 5 voxels: below 15
    cmap, rows = C.candidates(prob, [0.5, 0.2, 0.05, 0.01, 0.002], 15)
    assert [(k, round(s, 2), lev, nv) for k, s, lev, nv in rows] == [(1, 0.9, 0.5, 27), (2, 0.03, 0.01, 32)], rows
    assert cmap.max() == 2 and (cmap == 1).sum() == 27
    # patient score: highest malignant probability inside candidates only (the 0.99 voxel is in no candidate)
    p1 = np.zeros((N, N, N), np.float32)
    p1[7, 7, 7] = 0.7; p1[35, 35, 30] = 0.99
    close(C.patient_score(p1, cmap), 0.7)
    close(C.patient_score(p1, np.zeros_like(cmap)), 0.0)
    # converter end to end on one case, then the resume path that adds only missing patient scores
    npz = os.path.join(tmp, "npz")
    os.makedirs(npz)
    probs = np.stack([1 - prob, prob * 0.5, prob * 0.5]).astype(np.float32)   # malignant = half the lesion prob
    np.savez_compressed(os.path.join(npz, "MCT-LTDiag_A.npz"), probabilities=probs)
    cand_dir = os.path.join(tmp, "cand")
    conv = [sys.executable, "-I", os.path.join(HERE, "candidates_from_nnunet.py"), "--npz-dir", npz, "--release", rel,
            "--out", cand_dir]
    r = subprocess.run(conv, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    with open(os.path.join(cand_dir, "patient_scores.csv")) as fh:
        close(float(next(csv.DictReader(fh))["score"]), 0.45)                  # 0.9 * 0.5 in the core
    os.remove(os.path.join(cand_dir, "patient_scores.csv"))
    r = subprocess.run(conv, capture_output=True, text=True)
    assert r.returncode == 0 and "for 0 new cases, patient scores for 1" in r.stdout, (r.stdout, r.stderr)
    with open(os.path.join(cand_dir, "scores.csv")) as fh:
        assert len(list(csv.DictReader(fh))) == 2                               # candidates not written twice
    # paired comparison tool (evaluation/compare.py): exact McNemar by hand (n = 5: 2 / 2^5; n = 10, k = 1:
    # 2 * (C(10,0) + C(10,1)) / 2^10 = 22 / 1024) and a model compared with itself (difference 0, p = 1)
    import compare as CP
    close(CP.mcnemar(0, 5), 2 / 32); close(CP.mcnemar(1, 9), 22 / 1024); close(CP.mcnemar(3, 3), 1.0)
    cd = case_data(A, B, {1, 2})
    va, vb, diffs = CP.paired_bootstrap(cd, cd, 25)
    # resamples with one patient group only give an undefined AUROC (NaN); those are ignored, as in compare.boot_p
    assert all(np.nanmax(np.abs(d)) < 1e-12 for d in diffs.values() if np.isfinite(d).any())
    assert all(va[k] == vb[k] or va[k] != va[k] for k in va)
    assert all(CP.boot_p(d) == 1.0 for d in diffs.values() if (d == d).any())
    # grouped bootstrap (EXP-011, since 1.4): both cases in one group are always drawn together; self-comparison = 0
    va2, vb2, diffs2 = CP.paired_bootstrap(cd, cd, 25, groups=["p1", "p1"])
    assert all(np.nanmax(np.abs(d)) < 1e-12 for d in diffs2.values() if np.isfinite(d).any())
    assert all(va2[k] == vb2[k] or va2[k] != va2[k] for k in va2)
    print("PASS: scorer statuses, FROC points and means (both modes), AP, AUROC, malignant-only targets (1.3 default: "
          "statuses, AP, operating point, Dice, best F1, command line; --positive 1,2 = 1.2 numbers; 1.4 --background-classes "
          "and grouped bootstrap), "
          "operating point (recall / precision / F1 / Dice), best-F1 threshold, patient_scores.csv, patient "
          "sensitivity / specificity and best patient threshold, command line, "
          "candidate converter (candidates, patient score, resume), paired comparison (McNemar, self-comparison)")


if __name__ == "__main__":
    main()
