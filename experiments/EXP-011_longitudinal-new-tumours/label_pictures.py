#!/usr/bin/env python3
"""EXP-011a step 5: pictures of labelled tumours for the data lead's check of rule D4 (before it is frozen).

What: from labels/tumours.csv (step 4), a fixed random sample (seed 0) of tumours of TRAINING and VALIDATION pairs only
(test pairs are never used to tune the rule): --n-new new tumours (half < 10 mm, the rest larger), --n-already
already there, --n-unsure unsure (spread over the reasons). One picture per tumour, axial slice through the tumour's
centre, radiological view (patient's right on the left), window -200..200 HU:
  row 1, whole crop:      later scan | aligned earlier scan (black = not covered) | later scan with outlines
  row 2, 80 mm zoom (x3): the same three panels around the tumour
  outlines: red = this tumour, orange = the later scan's other tumours, blue = aligned earlier tumours,
            yellow = earlier ignore regions (fragments, rejected outlines)
  caption: picture number, label, reason, size, distance to the nearest earlier tumour, overlap (no patient ids).
Outputs (<labels>/pictures/): label_NN.png, index.csv (number, pair_id, tumour_id, label, reason, ...), and
review_sheet.csv (number, label, reason, size, "label right? (yes / no / unsure)", remarks) for the data lead.

Usage: python -I label_pictures.py [--n-new 12 --n-already 10 --n-unsure 8] [--out <dir>] [--limit N]
"""
import argparse
import os

import numpy as np
import pandas as pd
import SimpleITK as sitk
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
RED, ORANGE, BLUE, YELLOW = (255, 40, 40), (255, 150, 0), (80, 140, 255), (255, 230, 0)
ZOOM_MM = 80


def arr(p):
    return sitk.GetArrayFromImage(sitk.ReadImage(p))


def sample(T, n_new, n_already, n_unsure, seed=0):
    T = T[T.split.isin(["train", "val"]) & (T.set == "main")]   # main set: its aligned earlier scan is stored
    new = T[T.label == "new"]
    small = new[new.inplane_max_diameter_mm < 10]
    pick = [small.sample(min(len(small), n_new // 2), random_state=seed),
            new[new.inplane_max_diameter_mm >= 10].sample(min((new.inplane_max_diameter_mm >= 10).sum(), n_new - n_new // 2), random_state=seed),
            T[T.label == "already there"].sample(n_already, random_state=seed)]
    uns = T[T.label == "unsure"]
    per = max(1, n_unsure // max(1, uns.reason.nunique()))
    u = pd.concat([g.sample(min(len(g), per), random_state=seed) for _, g in uns.groupby("reason")])
    if len(u) < n_unsure:
        u = pd.concat([u, uns.drop(u.index).sample(min(len(uns) - len(u), n_unsure - len(u)), random_state=seed)])
    pick.append(u.head(n_unsure))
    return pd.concat(pick).reset_index(drop=True)


def panel(img, overlays, crop=None, scale=1):
    g = ((np.clip(img, -200, 200) + 200) / 400 * 255).astype(np.uint8)
    rgb = np.stack([g] * 3, -1)
    for m, col in overlays:
        rgb[m & ~ndimage.binary_erosion(m)] = col
    if crop is not None:
        rgb = rgb[crop]
    im = Image.fromarray(np.ascontiguousarray(rgb))
    return im.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST)


def draw(t, project, labels, aligned, path, number):
    cdir = os.path.join(project, "processed", "cancerverse_%s" % t.version, "cases", t.current_scan)
    cur = arr(os.path.join(cdir, "image.nii.gz"))
    ins = arr(os.path.join(cdir, "lesion_instances.nii.gz"))
    a = os.path.join(aligned, t.pair_id)
    pri, pri_ins, pri_lab = arr(os.path.join(a, "prior_on_current.nii.gz")), arr(os.path.join(a, "prior_instances_on_current.nii.gz")), \
        arr(os.path.join(a, "prior_label_on_current.nii.gz"))
    m = ins == int(t.tumour_id)
    zc, yc, xc = [int(round(v)) for v in np.argwhere(m).mean(0)]
    s = np.s_[zc]
    ov = [(ins[s] > 0) & ~m[s], ORANGE], [pri_lab[s] == 3, YELLOW], [pri_ins[s] > 0, BLUE], [m[s], RED]
    ov = [tuple(o) for o in ov]
    h = ZOOM_MM // 2
    y0, x0 = max(0, yc - h), max(0, xc - h)
    crop = np.s_[y0:y0 + ZOOM_MM, x0:x0 + ZOOM_MM]
    row1 = [panel(cur[s], []), panel(pri[s], []), panel(cur[s], ov)]
    row2 = [panel(cur[s], [], crop, 3), panel(pri[s], [], crop, 3), panel(cur[s], ov, crop, 3)]
    W = max(sum(p.size[0] for p in row1) + 20, sum(p.size[0] for p in row2) + 20)
    H = max(p.size[1] for p in row1) + max(p.size[1] for p in row2) + 50
    canvas = Image.new("RGB", (W, H))
    x = 0
    for p in row1:
        canvas.paste(p, (x, 34)); x += p.size[0] + 10
    x, y = 0, 34 + max(p.size[1] for p in row1) + 10
    for p in row2:
        canvas.paste(p, (x, y)); x += p.size[0] + 10
    d = "" if pd.isna(t.distance_mm) or t.distance_mm == "" else ", %.0f mm from the nearest earlier tumour" % float(t.distance_mm)
    cap = "#%02d | %s (%s) | %.0f mm in-plane%s | overlap IoU %.2f | %s -> %s, %d days" % (
        number, t.label.upper(), t.reason, t.inplane_max_diameter_mm, d, t.best_iou, t.prior_phase, t.current_phase, t.gap_days)
    ImageDraw.Draw(canvas).text((5, 8), cap, fill=(255, 255, 255))
    ImageDraw.Draw(canvas).text((5, 20), "columns: later scan | aligned earlier scan | outlines (red this tumour, orange other later "
                                "tumours, blue earlier tumours, yellow earlier ignore); row 2 = 80 mm zoom", fill=(200, 200, 200))
    canvas.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--out", default=None, help="default <HOPE_ROOT>/outputs/experiments/EXP-011a/labels/pictures")
    ap.add_argument("--n-new", type=int, default=12)
    ap.add_argument("--n-already", type=int, default=10)
    ap.add_argument("--n-unsure", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0, help="test: only the first N pictures")
    a = ap.parse_args()
    E = os.path.join(a.project, "outputs", "experiments", "EXP-011a")
    labels, aligned = os.path.join(E, "labels"), os.path.join(E, "aligned")
    out = a.out or os.path.join(labels, "pictures")
    os.makedirs(out, exist_ok=True)
    T = pd.read_csv(os.path.join(labels, "tumours.csv"))
    pairs = pd.read_csv(os.path.join(E, "pairs", "pairs.csv")).set_index("pair_id")
    S = sample(T, a.n_new, a.n_already, a.n_unsure)
    S = S.join(pairs[["prior_phase", "current_phase", "gap_days"]], on="pair_id")
    if a.limit:
        S = S.head(a.limit)
    rows = []
    for k, t in enumerate(S.itertuples(), 1):
        draw(t, a.project, labels, aligned, os.path.join(out, "label_%02d.png" % k), k)
        rows.append({"number": k, "picture": "label_%02d.png" % k, "pair_id": t.pair_id, "tumour_id": t.tumour_id, "split": t.split,
                     "label": t.label, "reason": t.reason, "inplane_max_diameter_mm": t.inplane_max_diameter_mm,
                     "distance_mm": t.distance_mm, "best_iou": t.best_iou})
    idx = pd.DataFrame(rows)
    idx.to_csv(os.path.join(out, "index.csv"), index=False, lineterminator="\n")
    sheet = idx.drop(columns=["pair_id", "tumour_id"]).assign(**{"label right? (yes / no / unsure)": "", "remarks": ""})
    sheet.to_csv(os.path.join(out, "review_sheet.csv"), index=False, lineterminator="\n")
    print("pictures: %d (%s)" % (len(idx), idx.label.value_counts().to_dict()))


if __name__ == "__main__":
    main()
