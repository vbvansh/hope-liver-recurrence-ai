#!/usr/bin/env python3
"""Pictures of one experiment's results for visual review: every found lesion, every missed lesion and every false
alarm at the experiment's lesion pass mark, on the portal-venous slice through it.

What: one PNG per item, two panels side by side: the whole axial slice of the case's crop (2x) and a 4x zoom of
64 x 64 mm around the item; a white box in the left panel marks the zoomed area. Colours: green = true lesion
outlines (the scored targets), red = the model's answer (candidates with score >= the pass mark used by the scorer),
yellow = ignore regions. A caption bar gives the status, lesion class and size, and scores (no patient ids). Radiological
view (patient's right on the left, anterior at the top; the release is LPS on a 1 mm grid), liver window
-100..200 HU. Folders found/, missed/, false_alarms/ with numbered files, and index.csv (one row per picture, with
case ids: keep on disk). Counts only on screen.

"Found" / "missed" use the pass mark: a lesion matched only by a candidate below it is "missed" (the index gives its
best score). False alarms = candidates at or above the pass mark that the scorer marked FP, FP_duplicate or
unverifiable (the main result counts all three as false positives).

Why: shows how a model behaves (what it misses, what fools it) without opening 3D volumes. Use validation pictures
to decide changes to a method; test pictures only to look at final behaviour (never tune on test).

Inputs: --release (cases/), --pred (candidates folder: <case>_candidates.nii.gz), --score (scorer output folder of the
same split: lesions.csv, candidates.csv, settings.json with the threshold used), --out.
Usage: python -I evaluation/pictures.py --release processed/v1 --pred <candidates_test> --score <score_test> --out <dir>
       [--limit N]
"""
import argparse
import csv
import json
import os
from collections import defaultdict

import numpy as np
import SimpleITK as sitk
from PIL import Image, ImageDraw
from scipy import ndimage

GREEN, RED, YELLOW, WHITE = (0, 220, 0), (255, 40, 40), (255, 220, 0), (255, 255, 255)
CLASS_NAME = {"1": "malignant", "2": "haemangioma"}
ZOOM_MM = 64


def read(path):
    return sitk.GetArrayFromImage(sitk.ReadImage(path))


def grey(slice_hu):
    return ((np.clip(slice_hu, -100, 200) + 100) / 300 * 255).astype(np.uint8)


def edges(mask2d):
    return mask2d & ~ndimage.binary_erosion(mask2d)


def overlay(img2d, truth2d, answer2d, ignore2d):
    rgb = np.stack([grey(img2d)] * 3, axis=-1)
    for m, colour in ((ignore2d, YELLOW), (truth2d, GREEN), (answer2d, RED)):
        rgb[edges(m)] = colour
    return rgb


def item_slice(mask3d):
    """Axial slice with the largest area of the item and its centre (row, col) on that slice."""
    area = mask3d.sum(axis=(1, 2))
    z = int(area.argmax())
    rows, cols = np.nonzero(mask3d[z])
    return z, int(round(rows.mean())), int(round(cols.mean()))


def picture(rgb, r, c, caption):
    h, w, _ = rgb.shape
    full = np.repeat(np.repeat(rgb, 2, axis=0), 2, axis=1)
    half = ZOOM_MM // 2
    pad = np.pad(rgb, ((half, half), (half, half), (0, 0)))
    zoom = pad[r:r + 2 * half, c:c + 2 * half]
    zoom = np.repeat(np.repeat(zoom, 4, axis=0), 4, axis=1)
    H = max(full.shape[0], zoom.shape[0])
    canvas = Image.new("RGB", (full.shape[1] + 10 + zoom.shape[1], H + 30), (0, 0, 0))
    canvas.paste(Image.fromarray(full), (0, 30))
    canvas.paste(Image.fromarray(zoom), (full.shape[1] + 10, 30))
    d = ImageDraw.Draw(canvas)
    y0, x0 = max(r - half, 0), max(c - half, 0)
    y1, x1 = min(r + half, h - 1), min(c + half, w - 1)
    d.rectangle([2 * x0, 30 + 2 * y0, 2 * x1, 30 + 2 * y1], outline=WHITE)
    d.text((5, 8), caption, fill=WHITE)
    return canvas


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--release", required=True)
    ap.add_argument("--pred", required=True)
    ap.add_argument("--score", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0, help="only the first N cases (tests)")
    args = ap.parse_args()
    thr = float(json.load(open(os.path.join(args.score, "settings.json")))["threshold"])
    lesions, cands = defaultdict(list), defaultdict(list)
    with open(os.path.join(args.score, "lesions.csv"), newline="") as f:
        for r in csv.DictReader(f):
            lesions[r["case_id"]].append(r)
    with open(os.path.join(args.score, "candidates.csv"), newline="") as f:
        for r in csv.DictReader(f):
            cands[r["case_id"]].append(r)
    cases = sorted(set(lesions) | set(cands))
    if args.limit:
        cases = cases[:args.limit]
    for sub in ("found", "missed", "false_alarms"):
        os.makedirs(os.path.join(args.out, sub), exist_ok=True)
    count = defaultdict(int)
    index = []
    for cid in cases:
        cd = os.path.join(args.release, "cases", cid)
        img_path = next(os.path.join(cd, n) for n in ("image_pvp.nii.gz", "image_ap.nii.gz", "image_dp.nii.gz", "image_nc.nii.gz", "image.nii.gz")  # image.nii.gz: CancerVerse v1
                        if os.path.exists(os.path.join(cd, n)))
        img = read(img_path)
        inst = read(os.path.join(cd, "lesion_instances.nii.gz"))
        lab = read(os.path.join(cd, "lesion_label.nii.gz"))
        cp = os.path.join(args.pred, cid + "_candidates.nii.gz")
        cand = read(cp) if os.path.exists(cp) else np.zeros(inst.shape, np.uint16)
        target_ids = [int(r["lesion_id"]) for r in lesions[cid]]
        answer_ids = [int(r["candidate"]) for r in cands[cid] if float(r["score"]) >= thr]
        truth = np.isin(inst, target_ids)
        answer = np.isin(cand, answer_ids) if answer_ids else np.zeros(inst.shape, bool)
        ignore = lab == 3
        items = []
        for r in lesions[cid]:
            sc = r["matched_score"]
            found = sc not in ("", "None") and float(sc) >= thr
            cls = CLASS_NAME.get(r["class"], r["class"])
            d = float(r["inplane_max_diameter_mm"]) if r["inplane_max_diameter_mm"] not in ("", "None") else float("nan")
            score_txt = ("score %.3f" % float(sc)) if sc not in ("", "None") else "no candidate overlaps it"
            items.append(("found" if found else "missed", inst == int(r["lesion_id"]),
                          "%s | %s, %.1f mm (%s) | %s | pass mark %.4g" % (
                              "FOUND" if found else "MISSED", cls, d, r["stratum"], score_txt, thr),
                          {"kind": "lesion", "item_id": r["lesion_id"], "class": cls, "diameter_mm": r["inplane_max_diameter_mm"],
                           "stratum": r["stratum"], "score": sc, "status": "found" if found else "missed"}))
        for r in cands[cid]:
            if r["status"] in ("FP", "FP_duplicate", "unverifiable") and float(r["score"]) >= thr:
                m = cand == int(r["candidate"])
                eq_d = (6 * m.sum() / np.pi) ** (1 / 3)
                label = {"FP": "FALSE ALARM", "FP_duplicate": "FALSE ALARM (2nd mark on a found lesion)",
                         "unverifiable": "FALSE ALARM (< 10 mm on a set without < 1 cm outlines)"}[r["status"]]
                items.append(("false_alarms", m, "%s | %.1f mm wide | score %.3f | pass mark %.4g" % (
                    label, eq_d, float(r["score"]), thr),
                    {"kind": "candidate", "item_id": r["candidate"], "class": "", "diameter_mm": "%.1f" % eq_d,
                     "stratum": "", "score": r["score"], "status": r["status"]}))
        for sub, mask, caption, meta in items:
            if not mask.any():
                continue
            z, rr, cc = item_slice(mask)
            rgb = overlay(img[z], truth[z], answer[z], ignore[z])
            count[sub] += 1
            name = "%s_%04d.png" % (sub, count[sub])
            picture(rgb, rr, cc, caption).save(os.path.join(args.out, sub, name))
            index.append({"folder": sub, "file": name, "case_id": cid, "slice_z": z, **meta})
    with open(os.path.join(args.out, "index.csv"), "w", newline="") as f:
        if index:
            w = csv.DictWriter(f, fieldnames=list(index[0]))
            w.writeheader()
            w.writerows(index)
    print("pictures: cases %d, found %d, missed %d, false alarms %d (pass mark %g)" % (
        len(cases), count["found"], count["missed"], count["false_alarms"], thr))


if __name__ == "__main__":
    main()
