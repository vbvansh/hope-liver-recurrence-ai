#!/usr/bin/env python3
"""Result pictures of two models on scan pairs (EXP-011b: later scan only vs + earlier scan; EXP-012: B vs B trained
with clean scans added): every new tumour (found or missed) and every false alarm, both models side by side.

What: one PNG per item, four columns: the aligned EARLIER scan (blue = its tumours), the LATER scan with the truth
(green = new tumour, blue = already there, yellow = unsure / ignore), the answer of model 1 and of model 2 (red = "new
tumour" marks at that model's own pass mark; the true new tumours stay thin green). Top row: the whole axial slice of
the crop (white box = zoomed area); bottom row: 64 x 64 mm around the item. Radiological view, liver window
-100..200 HU. The caption gives status, size, scores and days between the scans, never an id.
Folders: new_found_by_both/, new_found_only_<1>/, new_found_only_<2>/, new_missed_by_both/, false_alarm_<1>/,
false_alarm_<2>/ with numbered files, and index.csv (one row per picture, with pair ids: keep on disk, never commit).
"Found", "missed" and "false alarm" are the shared scorer's own calls (strict view: a mark on an already-there tumour is
a false alarm), so the picture counts equal the result tables.
Why: numbers do not show what a model does; the team looks at these. Use validation pictures to decide changes; test
pictures only to look (never tune on test).

Inputs: --view (evaluate_011b.sh's strict view: <view>/outputs/experiments/<run>/{pass_marks.json, score_<split>/,
candidates_<split>/}), --release (cases/ with the pair label maps), --images (<pair>_0000 later scan, <pair>_0001
aligned earlier scan), --aligned (earlier tumours on the later scan's grid; optional), --pairs (pairs.csv: days between).
Usage: python -I pair_pictures.py --view <strict> --split test --runs EXP-011b-A EXP-011b-B --names "later scan only"
       "with earlier scan" --release <pair_release> --images <imagesTs> --out <dir> [--workers 4] [--limit N]
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import SimpleITK as sitk
from PIL import Image, ImageDraw
from scipy import ndimage

GREEN, RED, YELLOW, BLUE, WHITE = (0, 220, 0), (255, 40, 40), (255, 220, 0), (90, 150, 255), (255, 255, 255)
HALF, COL, GAP = 32, 320, 8                                    # zoom half width (mm = voxels), column width, gap (pixels)


def read(path):
    return sitk.GetArrayFromImage(sitk.ReadImage(path))


def rows_of(path):
    return list(csv.DictReader(open(path))) if os.path.exists(path) and os.path.getsize(path) else []


def score_of(r):
    return None if r["matched_score"] in ("", "None") else float(r["matched_score"])


def draw(img2d, layers):
    rgb = np.stack([((np.clip(img2d, -100, 200) + 100) / 300 * 255).astype(np.uint8)] * 3, -1)
    for m, colour in layers:
        rgb[m & ~ndimage.binary_erosion(m)] = colour
    return rgb


def column(rgb, r, c, height):
    """Overview (scaled to the column width, zoom area as a white box) above the 5x zoom."""
    h, w, _ = rgb.shape
    f = min(COL / w, height / h)
    over = Image.fromarray(rgb).resize((max(1, int(w * f)), max(1, int(h * f))), Image.BILINEAR)
    ImageDraw.Draw(over).rectangle([(c - HALF) * f, (r - HALF) * f, (c + HALF) * f, (r + HALF) * f], outline=WHITE)
    pad = np.pad(rgb, ((HALF, HALF), (HALF, HALF), (0, 0)))[r:r + 2 * HALF, c:c + 2 * HALF]
    zoom = Image.fromarray(pad).resize((COL, COL), Image.NEAREST)
    out = Image.new("RGB", (COL, height + GAP + COL))
    out.paste(over, ((COL - over.size[0]) // 2, 0))
    out.paste(zoom, (0, height + GAP))
    return out


def render(job):
    """All pictures of one pair. job: pair id, paths, thresholds, items [(folder, file, kind, id, model, caption)]."""
    pid, a, items = job["pair"], job["args"], job["items"]
    later, earlier = read(os.path.join(a["images"], pid + "_0000.nii.gz")), read(os.path.join(a["images"], pid + "_0001.nii.gz"))
    lab, ins = (read(os.path.join(a["release"], "cases", pid, n + ".nii.gz")) for n in ("lesion_label", "lesion_instances"))
    old = np.zeros(lab.shape, bool)
    p = os.path.join(a["aligned"] or "", pid, "prior_instances_on_current.nii.gz")
    if a["aligned"] and os.path.exists(p):
        old = read(p) > 0
    cand = [read(os.path.join(f, pid + "_candidates.nii.gz")) for f in job["cand"]]
    marks = [np.isin(c, ids) if ids else np.zeros(lab.shape, bool) for c, ids in zip(cand, job["marks"])]
    done = 0
    for folder, name, kind, num, model, caption in items:
        m = (ins == num) if kind == "tumour" else (cand[model] == num)
        if not m.any():
            continue
        z = int(m.sum((1, 2)).argmax())
        r, c = (int(round(v.mean())) for v in np.nonzero(m[z]))
        h, w = lab.shape[1:]
        height = int(min(COL * h / w, 1.2 * COL))
        new, there, ignore = lab[z] == 1, lab[z] == 2, lab[z] == 3
        cols = [draw(earlier[z], [(old[z], BLUE)]), draw(later[z], [(ignore, YELLOW), (there, BLUE), (new, GREEN)])]
        cols += [draw(later[z], [(new, GREEN), (k[z], RED)]) for k in marks]
        heads = ["EARLIER scan (aligned), blue = tumours then", "LATER scan: green new, blue old, yellow unsure",
                 "Model: " + a["names"][0], "Model: " + a["names"][1]]
        sheet = Image.new("RGB", (4 * COL + 3 * GAP, 44 + height + GAP + COL))
        d = ImageDraw.Draw(sheet)
        d.text((5, 6), caption, fill=WHITE)
        for k, (rgb, head) in enumerate(zip(cols, heads)):
            x = k * (COL + GAP)
            d.text((x + 5, 26), head, fill=RED if k > 1 else WHITE)
            sheet.paste(column(rgb, r, c, height), (x, 44))
        path = os.path.join(a["out"], folder, name)
        sheet.save(path + ".part%d" % os.getpid(), format="PNG")
        os.replace(path + ".part%d" % os.getpid(), path)
        done += 1
    return done


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--view", required=True)
    ap.add_argument("--split", required=True)
    ap.add_argument("--runs", nargs=2, required=True)
    ap.add_argument("--names", nargs=2, required=True, help="short names of the two models (column titles, folder names)")
    ap.add_argument("--release", required=True)
    ap.add_argument("--images", required=True)
    ap.add_argument("--aligned", default=None)
    ap.add_argument("--pairs", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0, help="only the first N pairs with a picture (tests)")
    a = ap.parse_args()
    base = [os.path.join(a.view, "outputs", "experiments", r) for r in a.runs]
    thr = [json.load(open(os.path.join(b, "pass_marks.json")))["lesion_threshold"] for b in base]
    cases = [[l.strip() for l in open(os.path.join(b, a.split + "_cases.txt")) if l.strip()] for b in base]
    if cases[0] != cases[1]:
        sys.exit("STOP: the two models were not scored on the same pairs")
    cand_dir = [os.path.join(b, "candidates_" + a.split) for b in base]
    L = [{(r["case_id"], r["lesion_id"]): r for r in rows_of(os.path.join(b, "score_" + a.split, "lesions.csv"))} for b in base]
    if set(L[0]) != set(L[1]):
        sys.exit("STOP: the two models were not scored on the same tumours")
    days = {r["pair_id"]: r["gap_days"] for r in rows_of(a.pairs)} if a.pairs else {}
    tag = [re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-") for n in a.names]
    items, marks, index, count = defaultdict(list), [defaultdict(list), defaultdict(list)], [], Counter()

    def add(pid, folder, kind, num, model, caption, **meta):
        count[folder] += 1
        name = "%s_%04d.png" % (folder, count[folder])
        gap = " | %s days between the scans" % days[pid] if pid in days else ""
        items[pid].append((folder, name, kind, num, model, caption + gap))
        index.append({"folder": folder, "file": name, "pair_id": pid, "kind": kind, "item_id": num, **meta})

    for key in sorted(L[0]):
        s = [score_of(x[key]) for x in L]
        hit = [v is not None and v >= t for v, t in zip(s, thr)]
        folder = {(True, True): "new_found_by_both", (True, False): "new_found_only_" + tag[0],
                  (False, True): "new_found_only_" + tag[1], (False, False): "new_missed_by_both"}[tuple(hit)]
        r = L[0][key]
        say = ["%s: %s" % (n, "no mark" if v is None else "score %.3f %s %.3f, %s" % (v, ">=" if h else "<", t, "found" if h else "missed"))
               for n, v, h, t in zip(a.names, s, hit, thr)]
        size = "%.0f mm" % float(r["inplane_max_diameter_mm"]) if r["inplane_max_diameter_mm"] not in ("", "None") else "size unknown"
        add(key[0], folder, "tumour", int(key[1]), -1, "NEW TUMOUR, %s | %s" % (size, " | ".join(say)),
            stratum=r["stratum"], score_1=s[0], score_2=s[1])
    for k, b in enumerate(base):
        for r in rows_of(os.path.join(b, "score_" + a.split, "candidates.csv")):
            if not float(r["score"]) >= thr[k]:
                continue
            marks[k][r["case_id"]].append(int(r["candidate"]))
            if r["status"] not in ("TP", "neutral"):
                add(r["case_id"], "false_alarm_" + tag[k], "mark", int(r["candidate"]), k,
                    "FALSE ALARM of the model '%s'%s, score %.3f (pass mark %.3f)" % (
                        a.names[k], " (second mark on a found tumour)" if r["status"] == "FP_duplicate" else "", float(r["score"]), thr[k]),
                    stratum="", score_1=float(r["score"]) if k == 0 else None, score_2=float(r["score"]) if k == 1 else None)
    pairs = sorted(items)[:a.limit] if a.limit else sorted(items)
    for f in ["new_found_by_both", "new_missed_by_both"] + ["new_found_only_" + t for t in tag] + ["false_alarm_" + t for t in tag]:
        os.makedirs(os.path.join(a.out, f), exist_ok=True)
        for old in os.listdir(os.path.join(a.out, f)):   # a rerun with other results must not leave old numbers behind
            if old.startswith(f + "_") and ".png" in old:
                os.remove(os.path.join(a.out, f, old))
    args = {"release": a.release, "images": a.images, "aligned": a.aligned, "out": a.out, "names": a.names}
    jobs = [{"pair": p, "args": args, "items": items[p], "cand": cand_dir, "marks": [marks[0][p], marks[1][p]]} for p in pairs]
    with ProcessPoolExecutor(a.workers) as ex:              # raises when a worker is killed (never a silent hang)
        made = sum(ex.map(render, jobs))
    keep = set(pairs)
    with open(os.path.join(a.out, "index.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["folder", "file", "pair_id", "kind", "item_id", "stratum", "score_1", "score_2"], lineterminator="\n")
        w.writeheader()
        w.writerows(r for r in index if r["pair_id"] in keep)
    want = sum(len(items[p]) for p in pairs)
    print("%s: %d pictures of %d pairs (%s)" % (a.split, made, len(pairs), ", ".join("%s %d" % kv for kv in sorted(count.items()))))
    if made != want:
        sys.exit("STOP: %d pictures made, %d expected" % (made, want))


if __name__ == "__main__":
    main()
