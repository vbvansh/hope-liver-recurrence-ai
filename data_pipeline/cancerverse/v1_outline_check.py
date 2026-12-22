#!/usr/bin/env python3
"""CancerVerse v1 (HCC): check of doubtful tumour outlines, with pictures for the data lead.

What: every class-1 tumour of the standardised scans (processed/cancerverse_v1/qc/lesions_task_*.csv) that lies partly
or fully outside its scan's crop (in_crop_share < 1) or is larger than 200 mm in-plane. On the native scan: share of
its voxels inside the TotalSegmentator liver, distance to that liver (mm), mean HU inside it (air < -500, fat -500..-30,
soft tissue -30..150, bright > 150) and size. One picture per item: axial (left) and coronal (right) slice through the
outline's largest area, radiological view (patient's right on the left, anterior / head at the top), window -200..300
HU; red = this outline, blue = the scan's other tumours, green = automatic liver, yellow = the crop box. Lesion ids are
recomputed exactly as in v1_standardise.py.

Why: some CancerVerse outlines may be wrong (marks off the liver, or one outline over a huge region), as seen before
for MCT-LTDiag stray pieces and TCIA segments; the data lead decides keep / ignore from the pictures.

Outputs: outputs/cancerverse/v1_hcc/outline_check/{items.csv (with ids), review_sheet.csv (number, measurements, your
call, remarks), summary.md (counts only), pictures/check_NN.png (no ids)}.
Version 2 (14 Dec 2026): --version v2 --batch B checks the scans of CancerVerse v2 download batch B
(processed/cancerverse_v2/qc/lesions_b<B>_task_*.csv) with the same rule, before that batch's raw CTs are deleted
(the measurements and pictures need the native scan); output outputs/cancerverse/v2_general/outline_check/batch_<B>/,
pictures check_b<B>_NNN.png. Version 1 is unchanged (the default).

Decisions (v2, after the data lead's look at the pictures): --decide with --keep <numbers> (all others ignored) or
--ignore <numbers> (all others kept) and --date writes <out>/decisions.csv (number, cv_id, lesion_id, decision,
reviewed_by, date, where, giant, liver_share, distance_to_liver_mm, hu_kind: the columns of v1's decisions table) for
cancerverse/v1_relabel.py --version v2. Numbers like 1-5,9.
Rule from v2 batch 4 on (data lead, 22 Dec 2026: he ignored 172 of 172 such outlines in batches 1-3): outlines fully
outside the crop are ignored without a picture review (decisions.csv: reviewed_by = the rule); their pictures are still
drawn (spot checks) and --decide refuses a --keep number that points at one. --auto-ignore-outside / --no-auto-ignore-
outside override the default (on for v2 batch >= 4, off otherwise).

Usage: python -I v1_outline_check.py [--project <path>] [--limit N] [--version v2 --batch B]
       python -I v1_outline_check.py --version v2 --batch B --decide --keep 4,17 --date 2026-12-DD
"""
import argparse
import csv
import glob
import json
import os
import sys
from collections import Counter, defaultdict

import nibabel as nib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v1_standardise as V  # noqa: E402

RED, BLUE, GREEN, YELLOW, WHITE = (255, 40, 40), (80, 140, 255), (0, 220, 0), (255, 220, 0), (255, 255, 255)


def hu_kind(h):
    return "air" if h < -500 else "fat" if h < -30 else "soft tissue" if h <= 150 else "bright (vessel / bone / contrast)"


def canon(arr, affine):
    ornt = nib.orientations.io_orientation(affine)
    return nib.orientations.apply_orientation(arr, ornt), ornt


def view(a):
    return np.flip(a.T, axis=(0, 1))  # canonical RAS 2D (x, y or z) -> rows anterior / head at top, patient's right left


def edges(m):
    return m & ~ndimage.binary_erosion(m)


def panel(ct2, masks, box, aspect):
    """ct2, masks: 2D canonical arrays (x, second axis); box: ((x0, x1), (s0, s1)) canonical index ranges or None."""
    g = view(((np.clip(ct2, -200, 300) + 200) / 500 * 255).astype(np.uint8))
    rgb = np.stack([g] * 3, axis=-1)
    for m, col in masks:
        rgb[edges(view(m))] = col
    img = Image.fromarray(rgb)
    d = ImageDraw.Draw(img)
    if box is not None:
        nx, ns = ct2.shape
        (x0, x1), (s0, s1) = box
        d.rectangle([nx - 1 - x1, ns - 1 - s1, nx - 1 - x0, ns - 1 - s0], outline=YELLOW)
    w, h = img.size
    img = img.resize((w * 2, max(1, int(round(h * aspect * 2)))), Image.NEAREST)
    return img


def numbers(text):
    out = set()
    for part in filter(None, (text or "").split(",")):
        lo, _, hi = part.partition("-")
        out |= set(range(int(lo), int(hi or lo) + 1))
    return out


AUTO_RULE = "rule: fully outside the crop, no picture review (data lead, 2026-12-22)"


def auto_ignore_default(args):
    if args.auto_ignore_outside is not None:
        return args.auto_ignore_outside
    return args.version != "v1" and args.batch >= 4


def decide(out, args):
    """decisions.csv from the data lead's answers (picture numbers)."""
    if (args.keep is None) == (args.ignore is None) or not args.date:
        sys.exit("--decide needs exactly one of --keep / --ignore, and --date")
    items = list(csv.DictReader(open(os.path.join(out, "items.csv"))))
    listed = numbers(args.keep if args.keep is not None else args.ignore)
    if not listed <= {int(r["number"]) for r in items}:
        sys.exit("picture numbers not in items.csv: %s" % sorted(listed - {int(r["number"]) for r in items}))
    auto = auto_ignore_default(args)
    outside = {int(r["number"]) for r in items if r["where"] == "fully outside the crop"} if auto else set()
    if args.keep is not None and listed & outside:
        sys.exit("STOP: --keep lists outlines fully outside the crop, which the rule ignores without review: %s "
                 "(use --no-auto-ignore-outside to decide them by picture)" % sorted(listed & outside))
    rows = []
    for r in items:
        hit = int(r["number"]) in listed
        dec = ("keep" if hit else "ignore") if args.keep is not None else ("ignore" if hit else "keep")
        by = "data lead"
        if int(r["number"]) in outside:
            dec, by = "ignore", AUTO_RULE
        rows.append({"number": r["number"], "cv_id": r["cv_id"], "lesion_id": r["lesion_id"], "decision": dec,
                     "reviewed_by": by, "date": args.date, "where": r["where"], "giant": r["giant"],
                     "liver_share": r["liver_share"], "distance_to_liver_mm": r["distance_to_liver_mm"], "hu_kind": r["hu_kind"]})
    with open(os.path.join(out, "decisions.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["number", "cv_id", "lesion_id", "decision"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("decisions: %d outlines, keep %d, ignore %d (of them by the fully-outside rule: %d)" % (
        len(rows), sum(r["decision"] == "keep" for r in rows), sum(r["decision"] == "ignore" for r in rows),
        sum(r["reviewed_by"] == AUTO_RULE for r in rows)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--limit", type=int, default=0, help="only the first N scans (tests)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--version", choices=sorted(V.VERSIONS), default="v1")
    ap.add_argument("--batch", type=int, default=0, help="v2: download batch; required for v2")
    ap.add_argument("--decide", action="store_true", help="write decisions.csv from the review (no pictures)")
    ap.add_argument("--keep", default=None, help="--decide: picture numbers kept (all others ignored)")
    ap.add_argument("--ignore", default=None, help="--decide: picture numbers ignored (all others kept)")
    ap.add_argument("--date", default="", help="--decide: date of the review")
    ap.add_argument("--auto-ignore-outside", dest="auto_ignore_outside", action="store_true", default=None,
                    help="--decide: outlines fully outside the crop -> ignore without review (default for v2 batch >= 4)")
    ap.add_argument("--no-auto-ignore-outside", dest="auto_ignore_outside", action="store_false")
    args = ap.parse_args()
    P = args.project
    list_dir, rel_dir, _ = V.VERSIONS[args.version]
    if args.version != "v1" and args.batch < 1:
        sys.exit("--batch is required for %s" % args.version)
    out = args.out or os.path.join(P, "outputs", "cancerverse", list_dir, "outline_check",
                                   *([] if args.version == "v1" else ["batch_%d" % args.batch]))
    pic = "check_%02d.png" if args.version == "v1" else "check_b%d_%%03d.png" % args.batch
    if args.decide:
        return decide(out, args)
    os.makedirs(os.path.join(out, "pictures"), exist_ok=True)
    pattern = "lesions_task_*.csv" if args.version == "v1" else "lesions_b%d_task_*.csv" % args.batch
    rows = [r for f in sorted(glob.glob(os.path.join(P, "processed", rel_dir, "qc", pattern)))
            for r in csv.DictReader(open(f)) if r["class"] == "1"]
    items = [r for r in rows if float(r["in_crop_share"]) < 1 or float(r["inplane_max_diameter_mm"]) > 200]
    by_scan = defaultdict(list)
    for r in items:
        by_scan[r["cv_id"]].append(r)
    scans = sorted(by_scan)
    if args.limit:
        scans = scans[:args.limit]
    meta = {r["cv_id"]: r for r in csv.DictReader(open(os.path.join(P, "outputs", "cancerverse", list_dir, "scans.csv")))}
    out_rows, n = [], 0
    for cv in scans:
        ctp = os.path.join(P, "data", "CancerVerse", "ct", cv, "ct.nii.gz")
        ct_img = nib.load(ctp)
        aff, zooms = ct_img.affine, np.asarray(ct_img.header.get_zooms()[:3], float)
        ct = np.asarray(ct_img.dataobj, dtype=np.float32)
        liver = np.asarray(nib.load(os.path.join(P, "outputs", "liver_masks", "CancerVerse", cv, "liver_ct.nii.gz")).dataobj) > 0
        _, inst, _, _ = V.lesions_native(os.path.join(P, "data", "CancerVerse", "ct", cv, "segmentations", "liver_lesion.nii.gz"))
        dist = ndimage.distance_transform_edt(~liver, sampling=zooms) if liver.any() else None
        box_lps = json.load(open(os.path.join(P, "processed", rel_dir, "cases", cv, "case.json")))["crop_box_mm"]
        ctc, ornt = canon(ct, aff)
        livc, _ = canon(liver, aff)
        instc, _ = canon(inst, aff)
        zc = zooms[ornt[:, 0].astype(int)]
        caff = aff @ nib.orientations.inv_ornt_aff(ornt, ct.shape)
        lo, hi = np.array(box_lps[0]) * [-1, -1, 1], np.array(box_lps[1]) * [-1, -1, 1]   # LPS -> RAS
        corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        ijk = nib.affines.apply_affine(np.linalg.inv(caff), corners)
        bmin, bmax = np.floor(ijk.min(0)).astype(int), np.ceil(ijk.max(0)).astype(int)
        for r in by_scan[cv]:
            lid = int(r["lesion_id"])
            m = inst == lid
            share = float(liver[m].mean())
            d = float(dist[m].min()) if dist is not None else float("nan")
            hu = float(ct[m].mean())
            mc = instc == lid
            z = int(mc.sum(axis=(0, 1)).argmax())
            y = int(mc.sum(axis=(0, 2)).argmax())
            ax = panel(ctc[:, :, z], [(livc[:, :, z], GREEN), ((instc[:, :, z] > 0) & ~mc[:, :, z], BLUE), (mc[:, :, z], RED)],
                       ((bmin[0], bmax[0]), (bmin[1], bmax[1])) if bmin[2] <= z <= bmax[2] else None, zc[1] / zc[0])
            co = panel(ctc[:, y, :], [(livc[:, y, :], GREEN), ((instc[:, y, :] > 0) & ~mc[:, y, :], BLUE), (mc[:, y, :], RED)],
                       ((bmin[0], bmax[0]), (bmin[2], bmax[2])) if bmin[1] <= y <= bmax[1] else None, zc[2] / zc[0])
            n += 1
            where = ("fully outside the crop" if float(r["in_crop_share"]) == 0 else "partly outside the crop"
                     if float(r["in_crop_share"]) < 1 else "inside the crop")
            giant = float(r["inplane_max_diameter_mm"]) > 200
            cap = "#%02d | %s%s | %.0f mm in-plane, %s slices | %.0f %% in the liver, %.0f mm from it | mean %.0f HU (%s) | %s" % (
                n, where, ", GIANT outline" if giant else "", float(r["inplane_max_diameter_mm"]), r["slices"], 100 * share, d, hu,
                hu_kind(hu), meta[cv]["phase"])
            W, H = ax.size[0] + 10 + co.size[0], max(ax.size[1], co.size[1]) + 30
            canvas = Image.new("RGB", (W, H), (0, 0, 0))
            canvas.paste(ax, (0, 30))
            canvas.paste(co, (ax.size[0] + 10, 30))
            ImageDraw.Draw(canvas).text((5, 8), cap, fill=WHITE)
            canvas.save(os.path.join(out, "pictures", pic % n))
            out_rows.append({"number": n, "picture": pic % n, "cv_id": cv, "patient": r["patient"], "split": r["split"], "lesion_id": lid,
                             "phase": meta[cv]["phase"], "where": where, "giant": giant,
                             "inplane_max_diameter_mm": r["inplane_max_diameter_mm"], "slices": r["slices"],
                             "volume_ml": r["volume_ml"], "in_crop_share": r["in_crop_share"], "liver_share": round(share, 3),
                             "distance_to_liver_mm": round(d, 1), "mean_hu": round(hu, 1), "hu_kind": hu_kind(hu)})
        print("scan done: %d outlines so far" % n, flush=True)
    if not out_rows:
        print("no doubtful outlines")
    cols = list(out_rows[0]) if out_rows else ["number", "picture", "cv_id", "patient", "lesion_id"]
    with open(os.path.join(out, "items.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out_rows)
    sheet = [c for c in cols if c not in ("cv_id", "patient", "lesion_id")]
    with open(os.path.join(out, "review_sheet.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sheet + ["your_call (keep / ignore / unsure)", "remarks"], extrasaction="ignore")
        w.writeheader()
        w.writerows(out_rows)
    lines = ["# CancerVerse %s%s: doubtful tumour outlines (counts only)" % (
                 args.version, "" if args.version == "v1" else ", batch %d" % args.batch), "",
             "%d outlines in %d scans: fully outside the crop %d, partly %d, giant (> 200 mm) %d." % (
                 len(out_rows), len(scans), sum(r["where"] == "fully outside the crop" for r in out_rows),
                 sum(r["where"] == "partly outside the crop" for r in out_rows), sum(r["giant"] for r in out_rows)), "",
             "| Mean HU inside | Outlines |", "|---|---|"]
    lines += ["| %s | %d |" % kv for kv in sorted(Counter(r["hu_kind"] for r in out_rows).items())]
    lines += ["", "| Share inside the automatic liver | Outlines |", "|---|---|"]
    lines += ["| %s | %d |" % kv for kv in sorted(Counter("0 %" if r["liver_share"] == 0 else "< 50 %" if r["liver_share"] < 0.5
                                                         else ">= 50 %" for r in out_rows).items())]
    lines += ["", "| Distance to the automatic liver | Outlines |", "|---|---|"]
    lines += ["| %s | %d |" % kv for kv in sorted(Counter("touching (0 mm)" if r["distance_to_liver_mm"] == 0 else "<= 10 mm"
                                                         if r["distance_to_liver_mm"] <= 10 else "> 10 mm" for r in out_rows).items())]
    with open(os.path.join(out, "summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
