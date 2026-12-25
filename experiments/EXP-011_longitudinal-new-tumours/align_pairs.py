#!/usr/bin/env python3
"""EXP-011a step 2: align each pair's earlier scan onto its later ("current") scan (choice D5, 14 Dec 2026).

What, per pair of outputs/experiments/EXP-011a/pairs/pairs.csv (both scans = our standardised CancerVerse scans:
1 mm LPS grids, each cropped around its own liver; the two visits' scanner positions are not comparable):
  1. start: translation that puts the earlier scan's automatic liver centre on the current one's (as for PLC phases),
     applied by moving the earlier scan's grid origin by -shift (shift.txt records it); elastix and every warp then
     work on that moved grid, so no external initial-transform file has to be chained (a 3-pair test on 14 Dec showed
     the warps losing a chained start file: livers 376 mm off); a built-in check compares elastix's own warped image
     with the image re-warped from the saved maps (chain_check_hu, must be < 1 HU);
  2. elastix (itk-elastix, mutual information): affine, then the B-spline map of our phase registration (default map,
     3 resolutions, 20 mm grid), with a fixed-image mask = the current liver + 20 mm, so spine, ribs and body wall
     do not drive the fit (CLAUDE.md: judge and fit the liver, not the box);
  3. warp onto the current grid with the same transform: the earlier image (linear), its liver, tumour labels and
     tumour ids (nearest), and a "covered" mask (current voxels the earlier scan reaches); uncovered image voxels = -200;
  4. quality (CLAUDE.md: never only the organ overlap that drove the fit): liver Dice of the warped earlier liver with
     the current liver after the start shift and at the end, edge agreement (gradient NCC) inside the current liver
     + 5 mm before / after, share of the current liver covered; flags: liver Dice < 0.85, coverage < 0.8, failure;
  5. one picture per pair for the data lead: axial + coronal through the current liver centre, and axial through the
     largest current tumour (if any): current scan | aligned earlier scan | current scan with outlines (green current liver, yellow aligned earlier liver, red current
     tumours, blue aligned earlier tumours); radiological view; caption = pair id + numbers (no patient ids).
Storage (D7): the warped image and liver only for the sets given in --store (default: main); since 18 Dec the small
tumour maps (earlier labels, ids, covered mask) for every pair, so step 4 can label every set; transforms and QC for all.
--versions v2 restricts the run to those pairs (the v2 array job).

Outputs (--out, default <HOPE_ROOT>/outputs/experiments/EXP-011a/aligned/): <pair_id>/{shift.txt, affine.txt,
bspline.txt, [prior_on_current, prior_liver_on_current, prior_label_on_current, prior_instances_on_current,
covered].nii.gz}, qc/task_<k>.csv (one row per pair), pictures/<pair_id>.png. A finished pair (its qc row + files)
is skipped on rerun. Logs: counts only.

Usage: python -I align_pairs.py [--sets main other_phase ...] --task K [--per-task 10] [--threads 4]
       python -I align_pairs.py --only V1-00012 V1-00345 ... --out <scratch>     (test)
"""
import argparse
import csv
import glob
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import SimpleITK as sitk
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "data_pipeline", "steps"))
import register_plc as RP  # noqa: E402  (dice, grad_ncc, write_translation, centre_mm: the release's helpers)

MASK_MM, BAND_MM = 20.0, 5.0
FLAG_DICE, FLAG_COVER = 0.85, 0.8
QC = ["pair_id", "version", "set", "split", "gap_days", "prior_phase", "current_phase", "status", "chain_check_hu",
      "liver_centre_distance_mm",
      "liver_dice_shift", "liver_dice_after", "edge_ncc_shift", "edge_ncc_after", "current_liver_covered", "flag",
      "stored", "seconds"]


def to_itk(itk, img, dtype=np.float32):
    x = itk.GetImageFromArray(np.ascontiguousarray(sitk.GetArrayFromImage(img).astype(dtype)))
    x.SetSpacing(img.GetSpacing()); x.SetOrigin(img.GetOrigin())
    x.SetDirection(itk.matrix_from_array(np.array(img.GetDirection()).reshape(3, 3)))
    return x


def warp(itk, tpo_maps, img, nearest, default=0.0):
    """Apply the transform maps (shift file is chained through the first map) to a SimpleITK image."""
    tpo = itk.ParameterObject.New()
    for m in tpo_maps:
        m = dict(m)
        if nearest:
            m["FinalBSplineInterpolationOrder"] = ["0"]
        m["DefaultPixelValue"] = [str(default)]
        tpo.AddParameterMap(m)
    return itk.GetArrayFromImage(itk.transformix_filter(to_itk(itk, img), tpo, log_to_console=False))


def save_like(arr, ref, path, dtype):
    img = sitk.GetImageFromArray(arr.astype(dtype))
    img.CopyInformation(ref)
    part = path[:-7] + ".part%d.nii.gz" % os.getpid()
    sitk.WriteImage(img, part, True)
    os.replace(part, path)


def picture(cur, pri, cur_liv, pri_liv, cur_les, pri_les, covered, caption, path):
    zc, yc, _ = [int(round(v)) for v in np.argwhere(cur_liv).mean(0)]
    views = [(np.s_[zc], False), (np.s_[:, yc, :], True)]
    if (cur_les > 0).any():                                       # axial slice through the largest current tumour
        ids, n = np.unique(cur_les[cur_les > 0], return_counts=True)
        zt = int(round(np.argwhere(cur_les == ids[n.argmax()])[:, 0].mean()))
        views.append((np.s_[zt], False))
    g = lambda a: ((np.clip(a, -200, 200) + 200) / 400 * 255).astype(np.uint8)  # noqa: E731
    edge = lambda m: m & ~ndimage.binary_erosion(m)  # noqa: E731
    panels = []
    for sl, flip in views:                                          # axial (LPS: as is = radiological), coronal
        f = (lambda a: a[::-1]) if flip else (lambda a: a)              # coronal: head at the top
        c, p = f(g(cur[sl])), f(g(np.where(covered[sl], pri[sl], -200)))
        o = np.stack([c] * 3, -1)
        for m, col in ((cur_liv, (0, 220, 0)), (pri_liv, (255, 220, 0)), (cur_les > 0, (255, 40, 40)), (pri_les > 0, (80, 140, 255))):
            o[edge(f(m[sl]))] = col
        panels.append([np.stack([c] * 3, -1), np.stack([p] * 3, -1), o])
    rows = [np.concatenate([np.pad(x, ((0, 0), (0, 6), (0, 0))) for x in r], 1) for r in panels]
    w = max(r.shape[1] for r in rows)
    sheet = np.concatenate([np.pad(r, ((0, 6), (0, w - r.shape[1]), (0, 0))) for r in rows], 0)
    im = Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST)
    canvas = Image.new("RGB", (im.size[0], im.size[1] + 28))
    canvas.paste(im, (0, 28))
    ImageDraw.Draw(canvas).text((5, 8), caption, fill=(255, 255, 255))
    canvas.save(path)


def align(itk, pr, project, out, store, threads):
    t0 = time.time()
    cases = os.path.join(project, "processed", "cancerverse_%s" % pr.version, "cases")
    cd, pd_ = os.path.join(cases, pr.current_scan), os.path.join(cases, pr.prior_scan)
    row = {k: pr[k] for k in ("pair_id", "version", "set", "split", "gap_days", "prior_phase", "current_phase")}
    folder = os.path.join(out, pr.pair_id)
    os.makedirs(folder, exist_ok=True)
    f_img = sitk.ReadImage(os.path.join(cd, "image.nii.gz"), sitk.sitkFloat32)
    f_liv = sitk.ReadImage(os.path.join(cd, "liver.nii.gz"), sitk.sitkUInt8)
    m_img = sitk.ReadImage(os.path.join(pd_, "image.nii.gz"), sitk.sitkFloat32)
    m_liv = sitk.ReadImage(os.path.join(pd_, "liver.nii.gz"), sitk.sitkUInt8)
    f_arr, f_mask = sitk.GetArrayFromImage(f_img), sitk.GetArrayFromImage(f_liv) > 0
    sp = f_img.GetSpacing()[::-1]
    shift = RP.centre_mm(m_liv) - RP.centre_mm(f_liv)          # current point x -> earlier point x + shift
    row["liver_centre_distance_mm"] = round(float(np.linalg.norm(shift)), 1)
    def moved(img):   # earlier scan's grid moved by -shift: current point x now falls on earlier point x + shift
        out = sitk.Image(img)
        out.SetOrigin(tuple(float(v) for v in np.array(img.GetOrigin()) - shift))
        return out
    m_img, m_liv = moved(m_img), moved(m_liv)
    shifted_liv = sitk.GetArrayFromImage(sitk.Resample(m_liv, f_liv, sitk.Transform(), sitk.sitkNearestNeighbor, 0)) > 0
    shifted_img = sitk.GetArrayFromImage(sitk.Resample(m_img, f_img, sitk.Transform(), sitk.sitkLinear, -200.0))
    band = ndimage.distance_transform_edt(~f_mask, sampling=sp) <= BAND_MM
    row["liver_dice_shift"] = round(RP.dice(f_mask, shifted_liv), 4)
    row["edge_ncc_shift"] = round(RP.grad_ncc(f_arr, shifted_img, sp, band), 4)
    del shifted_liv, shifted_img
    shift_file = os.path.join(folder, "shift.txt")
    RP.write_translation(shift, f_img, Path(shift_file))
    fmask = (ndimage.distance_transform_edt(~f_mask, sampling=sp) <= MASK_MM).astype(np.uint8)
    mask_img = sitk.GetImageFromArray(fmask); mask_img.CopyInformation(f_img)
    po = itk.ParameterObject.New()
    po.AddParameterMap(po.GetDefaultParameterMap("affine"))
    po.AddParameterMap(po.GetDefaultParameterMap("bspline", 3, 20.0))
    result, tp = itk.elastix_registration_method(
        to_itk(itk, f_img), to_itk(itk, m_img), parameter_object=po, fixed_mask=to_itk(itk, mask_img, np.uint8),
        log_to_console=False)
    maps = [tp.GetParameterMap(i) for i in range(tp.GetNumberOfParameterMaps())]
    for i, name in enumerate(("affine.txt", "bspline.txt")[:len(maps)]):
        part = os.path.join(folder, name + ".part%d" % os.getpid())
        tp.WriteParameterFile(maps[i], part)
        os.replace(part, os.path.join(folder, name))
    ones = sitk.Image(m_img.GetSize(), sitk.sitkUInt8) + 1
    ones.CopyInformation(m_img)
    covered = warp(itk, maps, ones, nearest=True) > 0.5
    r_img = itk.GetArrayFromImage(result)
    again = warp(itk, maps, m_img, nearest=False)
    row["chain_check_hu"] = round(float(np.abs(r_img - again)[covered].max()) if covered.any() else float("nan"), 3)
    if not row["chain_check_hu"] < 1.0:
        raise RuntimeError("re-applied transform differs from elastix's result (chain check %s HU)" % row["chain_check_hu"])
    w_img = np.where(covered, np.clip(np.round(r_img), -200, 200), -200)
    del result, r_img, again
    w_liv = warp(itk, maps, m_liv, nearest=True) > 0.5
    row["liver_dice_after"] = round(RP.dice(f_mask, w_liv), 4)
    row["edge_ncc_after"] = round(RP.grad_ncc(f_arr, w_img, sp, band), 4)
    row["current_liver_covered"] = round(float(covered[f_mask].mean()), 4)
    lab_p = os.path.join(pd_, "lesion_label.nii.gz")
    w_lab = w_ins = np.zeros(f_arr.shape, np.uint16)
    if os.path.exists(lab_p):
        w_lab = np.round(warp(itk, maps, moved(sitk.ReadImage(lab_p)), nearest=True)).astype(np.uint8)
        w_ins = np.round(warp(itk, maps, moved(sitk.ReadImage(os.path.join(pd_, "lesion_instances.nii.gz"))),
                              nearest=True)).astype(np.uint16)
    flags = [f for f, bad in (("liver Dice < %.2f" % FLAG_DICE, row["liver_dice_after"] < FLAG_DICE),
                              ("coverage < %.1f" % FLAG_COVER, row["current_liver_covered"] < FLAG_COVER)) if bad]
    row["flag"] = "; ".join(flags)
    row["stored"] = pr.set in store
    keep = [(w_lab, "prior_label_on_current", np.uint8), (covered, "covered", np.uint8)]
    if row["stored"]:
        keep = [(w_img, "prior_on_current", np.int16), (w_liv, "prior_liver_on_current", np.uint8)] + keep
    for arr, name, dt in keep + [(w_ins, "prior_instances_on_current", np.uint16)]:   # ids last: marks the maps complete
        save_like(arr, f_img, os.path.join(folder, name + ".nii.gz"), dt)
    cur_les = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(cd, "lesion_instances.nii.gz"))) \
        if os.path.exists(os.path.join(cd, "lesion_instances.nii.gz")) else np.zeros(f_arr.shape, np.uint16)
    cap = "%s | %s -> %s, %d days | liver Dice %.2f -> %.2f | edges %.2f -> %.2f | covered %.0f %%%s" % (
        pr.pair_id, pr.prior_phase, pr.current_phase, pr.gap_days, row["liver_dice_shift"], row["liver_dice_after"],
        row["edge_ncc_shift"], row["edge_ncc_after"], 100 * row["current_liver_covered"], " | FLAG: " + row["flag"] if flags else "")
    os.makedirs(os.path.join(out, "pictures"), exist_ok=True)
    picture(f_arr, w_img, f_mask, w_liv, cur_les, w_ins, covered, cap, os.path.join(out, "pictures", pr.pair_id + ".png"))
    row["status"] = "ok"
    row["seconds"] = round(time.time() - t0, 1)
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--pairs", default=None, help="default <project>/outputs/experiments/EXP-011a/pairs/pairs.csv")
    ap.add_argument("--out", default=None, help="default <project>/outputs/experiments/EXP-011a/aligned")
    ap.add_argument("--sets", nargs="+", default=["main", "other_phase", "prior_not_outlined", "prior_fragments_only"])
    ap.add_argument("--store", nargs="+", default=["main"], help="sets whose warped files are kept (D7)")
    ap.add_argument("--splits", nargs="+", default=["train", "val", "test"], help="only pairs of these splits")
    ap.add_argument("--pvpv-only", action="store_true", help="only pairs with both scans portal-venous (EXP-012)")
    ap.add_argument("--task", type=int, default=1)
    ap.add_argument("--per-task", type=int, default=10)
    ap.add_argument("--only", nargs="*", help="these pair ids only (tests)")
    ap.add_argument("--versions", nargs="+", default=["v1", "v2"], help="only pairs of these CancerVerse versions")
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args()
    out = a.out or os.path.join(a.project, "outputs", "experiments", "EXP-011a", "aligned")
    pairs = pd.read_csv(a.pairs or os.path.join(a.project, "outputs", "experiments", "EXP-011a", "pairs", "pairs.csv"))
    pairs = pairs[pairs.set.isin(a.sets) & pairs.version.isin(a.versions) & pairs.split.isin(a.splits)].reset_index(drop=True)
    if a.pvpv_only:
        pairs = pairs[(pairs.prior_phase == "portal_venous") & (pairs.current_phase == "portal_venous")].reset_index(drop=True)
    todo = pairs[pairs.pair_id.isin(a.only)] if a.only else pairs.iloc[(a.task - 1) * a.per_task: a.task * a.per_task]
    os.makedirs(os.path.join(out, "qc"), exist_ok=True)
    qc_path = os.path.join(out, "qc", ("task_%04d.csv" % a.task) if not a.only else "only_%d.csv" % os.getpid())
    done = set()
    for f in glob.glob(os.path.join(out, "qc", "*.csv")):
        done |= {r["pair_id"] for r in csv.DictReader(open(f)) if r["status"] == "ok"}
    import itk  # slow import (~20 s)
    itk.MultiThreaderBase.SetGlobalDefaultNumberOfThreads(a.threads)   # never number_of_threads= (segfault, 0.20.0)
    n = 0
    with open(qc_path, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=QC, extrasaction="ignore", lineterminator="\n")
        if fh.tell() == 0:
            w.writeheader()
        for k, (_, pr) in enumerate(todo.iterrows(), 1):
            need = ["prior_instances_on_current"] + (["prior_on_current"] if pr.set in a.store else [])
            if pr.pair_id in done and all(os.path.exists(os.path.join(out, pr.pair_id, x + ".nii.gz")) for x in need):
                continue   # aligned and every file this run would store exists (else aligned again; readers keep one ok row)
            try:
                row = align(itk, pr, a.project, out, set(a.store), a.threads)
            except Exception as e:  # recorded; the task goes on
                row = {k2: pr[k2] for k2 in ("pair_id", "version", "set", "split", "gap_days", "prior_phase", "current_phase")}
                row["status"] = "failed: %s: %s" % (type(e).__name__, str(e).strip().splitlines()[-1][:150] if str(e).strip() else "")
            w.writerow(row)
            fh.flush()
            n += 1
            print("[%d/%d] %s: %s, liver Dice %s -> %s, edges %s -> %s, covered %s, %s s%s" % (
                k, len(todo), row["set"], row["status"].split(":")[0], row.get("liver_dice_shift", "-"), row.get("liver_dice_after", "-"),
                row.get("edge_ncc_shift", "-"), row.get("edge_ncc_after", "-"), row.get("current_liver_covered", "-"),
                row.get("seconds", "-"), " FLAG " + row["flag"] if row.get("flag") else ""), flush=True)
    print("done: %d pairs aligned in this run" % n)


if __name__ == "__main__":
    main()
