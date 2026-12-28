#!/usr/bin/env python3
"""EXP-014 part A, step 3: the blinded picture check, and its result.

make: 60 places on EARLIER scans of VALIDATION patients, in random order, one picture each, without any outline or hint:
  30 "early" places: a new tumour (< 20 mm) was outlined there on the NEXT scan, and the place was already dark
  30 controls: healthy places of the same kind of scans, equally dark (matched one by one), where no scan has an outline
At most 2 early places per patient. The reader does not know which is which: only when early places are called "tumour"
clearly more often than controls are they really early tumours and not just dark spots.
Picture: the whole slice (white box = zoomed area), five zoomed slices from 6 mm below to 6 mm above, and the zoomed front and side view; marks at the
edges point to the centre. Window 0 to 180 HU, radiological view.
Output: <out>/reading/place_01.png ..., <out>/reading/your_answers.csv (to fill in), <out>/reading_key/key.csv (do NOT open
before answering).
result: joins the filled-in answers with the key: share called "tumour" per group, difference with a 95 % interval
(bootstrap over patients), counts only; and makes side-by-side pictures (earlier scan | later scan with the outline) of the
30 early places in <out>/reading_solution/.
Part B, step 4 (training patients, places picked by pick_places.py): result --out <HOPE_ROOT>/outputs/experiments/EXP-014/partB
Answers: 1 looks like a tumour, 2 something else (vessel, cyst, fat, edge), 3 nothing there, 4 cannot tell.
Usage: python -I reading.py make | result [--out <folder>]
"""
import argparse
import csv
import glob
import os
import sys

import numpy as np
import pandas as pd
import SimpleITK as sitk
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
HALF, Z = 24, 6                    # zoom half width in mm, zoom factor


def read(p):
    return sitk.GetArrayFromImage(sitk.ReadImage(p))


def grey(a, lo=0, hi=180):
    return ((np.clip(a, lo, hi) - lo) / (hi - lo) * 255).astype(np.uint8)


def tile(a, r, c, title, outline=None):
    """Zoom of a 2D slice around (r, c), ticks at the edges, title above."""
    pad = np.pad(a.astype(np.float32), HALF, constant_values=-200)[r:r + 2 * HALF, c:c + 2 * HALF]
    im = np.stack([grey(pad)] * 3, -1)
    im = np.asarray(Image.fromarray(im).resize((2 * HALF * Z,) * 2, Image.BICUBIC)).copy()
    if outline is not None:
        o = np.pad(outline, HALF)[r:r + 2 * HALF, c:c + 2 * HALF].repeat(Z, 0).repeat(Z, 1)
        im[o & ~nd.binary_erosion(o, iterations=2)] = (0, 220, 0)
    t = Image.new("RGB", (im.shape[1], im.shape[0] + 16))
    t.paste(Image.fromarray(im), (0, 16))
    d = ImageDraw.Draw(t)
    d.text((3, 2), title, fill=(255, 255, 255))
    m, n = HALF * Z, 2 * HALF * Z
    for x in ([(m, 16), (m, 34)], [(m, n - 2), (m, n + 16)], [(0, 16 + m), (18, 16 + m)], [(n - 18, 16 + m), (n, 16 + m)]):
        d.line(x, fill=(255, 220, 0), width=2)
    return t


def sheet(scan, p, head, outline=None):
    z, y, x = p
    s = lambda k: scan[min(max(z + k, 0), scan.shape[0] - 1)]  # noqa: E731
    o = lambda k: None if outline is None else outline[min(max(z + k, 0), scan.shape[0] - 1)]  # noqa: E731
    w = 2 * HALF * Z
    whole = Image.fromarray(grey(s(0))).convert("RGB")
    f = min(w / whole.size[0], w / whole.size[1])
    whole = whole.resize((int(whole.size[0] * f), int(whole.size[1] * f)), Image.BICUBIC)
    ImageDraw.Draw(whole).rectangle([(x - HALF) * f, (y - HALF) * f, (x + HALF) * f, (y + HALF) * f], outline=(255, 255, 255))
    box = Image.new("RGB", (w, w + 16))
    box.paste(whole, (0, 16))
    ImageDraw.Draw(box).text((3, 2), "whole slice, box = zoomed area", fill=(255, 255, 255))
    tiles = [box, tile(s(0), y, x, "THE PLACE (centre of the marks)", o(0)), tile(scan[::-1, y, :], scan.shape[0] - 1 - z, x, "from the front", None if outline is None else outline[::-1, y, :]),
             tile(scan[::-1, :, x], scan.shape[0] - 1 - z, y, "from the side", None if outline is None else outline[::-1, :, x])]
    tiles += [tile(s(k), y, x, "%d mm %s" % (abs(k), "above" if k > 0 else "below"), o(k)) for k in (-6, -3, 3, 6)]
    g = 6
    out = Image.new("RGB", (4 * w + 3 * g, 24 + 2 * (w + 16) + g))
    ImageDraw.Draw(out).text((5, 6), head, fill=(255, 255, 255))
    for k, t in enumerate(tiles):
        out.paste(t, ((k % 4) * (w + g), 24 + (k // 4) * (w + 16 + g)))
    return out


def pick(T, H, n, seed=0):
    """n early places (<= 2 per patient) and, for each, the unused healthy place with the nearest darkness."""
    limit = H.dark_before.quantile(0.05)
    e = T[(T.dark_before < limit) & T.stratum.isin(["<10", "10-19"])].sample(frac=1, random_state=seed)
    e = e.groupby("patient", sort=False).head(2).head(n)
    h = H[H.dark_before < limit].sample(frac=1, random_state=seed).copy()
    c, used = [], {}
    for v in e.dark_before:
        ok = h[h.patient.map(lambda p: used.get(p, 0) < 2)]
        if not len(ok):
            break
        i = (ok.dark_before - v).abs().idxmin()
        used[h.patient[i]] = used.get(h.patient[i], 0) + 1
        c.append(h.loc[i])
        h = h.drop(i)
    return limit, e, pd.DataFrame(c)


def table(out, name, split=None):
    x = [pd.read_csv(f) for f in sorted(glob.glob(os.path.join(out, "measure", name + "_*.csv")))]
    d = pd.concat([q for q in x if len(q)] or x[:1], ignore_index=True)            # empty files would turn numbers into text
    return d[d.split == split] if split else d


def make(out, aligned, n):
    if os.path.exists(os.path.join(out, "reading", "your_answers.csv")):
        a = pd.read_csv(os.path.join(out, "reading", "your_answers.csv"), dtype=str)
        if a.answer.notna().any():
            sys.exit("STOP: there are answers already; not overwritten")
    T, H = table(out, "tumours", "val"), table(out, "places", "val")
    limit, e, c = pick(T[pd.to_numeric(T.dark_before, errors="coerce").notna()].astype({"dark_before": float}), H, n)
    k = pd.concat([e.assign(group="early")[["pair_id", "patient", "tumour_id", "z", "y", "x", "dark_before", "group"]],
                   c.assign(group="control", tumour_id="")[["pair_id", "patient", "tumour_id", "z", "y", "x", "dark_before", "group"]]])
    k = write_places(k, out, aligned)
    q = lambda d: "%.1f (%.1f to %.1f)" % tuple(d.dark_before.quantile([.5, .25, .75]))  # noqa: E731
    print("pictures %d: early %d of %d patients, control %d of %d patients; darkness (noise units), median and quartiles: early %s, control %s" % (
        len(k), len(e), e.patient.nunique(), len(c), c.patient.nunique(), q(e), q(c)))


def write_places(k, out, aligned):
    """Random order, one picture per place, the empty answer sheet and the key (also used by pick_places.py)."""
    k = k.sample(frac=1, random_state=1).reset_index(drop=True)
    k.insert(0, "number", range(1, len(k) + 1))
    for d in ("reading", "reading_key"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    for r in k.itertuples():
        scan = read(os.path.join(aligned, r.pair_id, "prior_on_current.nii.gz"))
        sheet(scan, (int(r.z), int(r.y), int(r.x)), "Place %02d      1 = looks like a tumour    2 = something else (vessel, cyst, fat, edge)    3 = nothing there    4 = cannot tell" % r.number).save(
            os.path.join(out, "reading", "place_%02d.png" % r.number))
    k.to_csv(os.path.join(out, "reading_key", "key.csv"), index=False, lineterminator="\n")
    with open(os.path.join(out, "reading", "your_answers.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["number", "answer", "remark"])
        w.writerows([[i, "", ""] for i in k.number])
    return k


def result(out, aligned, release_dirs):
    a = pd.read_csv(os.path.join(out, "reading", "your_answers.csv"), dtype=str)
    k = pd.read_csv(os.path.join(out, "reading_key", "key.csv"), dtype={"tumour_id": str})
    a["answer"] = a.answer.str.strip()
    if a.answer.isna().any() or not a.answer.isin(list("1234")).all():
        sys.exit("STOP: %d of %d places have no answer 1-4 yet" % ((~a.answer.isin(list("1234"))).sum(), len(a)))
    d = k.merge(a.astype({"number": int}), on="number")
    L = ["# EXP-014: blinded picture check (%s patients, earlier scans; counts only)" % ("training" if "judge" in k else "validation"), "", "| Group | Places | 1 looks like a tumour | 2 something else | 3 nothing there | 4 cannot tell |", "|---|---|---|---|---|---|"]
    for g, name in (("early", "a tumour was outlined there at the next scan"), ("control", "healthy place, equally suspicious for the judge" if "judge" in k else "equally dark healthy place")):
        s = d[d.group == g]
        L.append("| %s | %d | %s |" % (name, len(s), " | ".join("%d (%.0f %%)" % ((s.answer == v).sum(), 100 * (s.answer == v).mean()) for v in "1234")))
    y = d.assign(t=d.answer == "1")
    rng, pats = np.random.default_rng(0), d.patient.unique()
    by, b = {p: g for p, g in y.groupby("patient")}, []
    for _ in range(2000):
        s = pd.concat([by[p] for p in rng.choice(pats, len(pats))])
        m = s.groupby("group").t.mean()
        if len(m) == 2:
            b.append(m["early"] - m["control"])
    m = y.groupby("group").t.mean()
    L += ["", "Called \"tumour\": early %.0f %%, control %.0f %%, difference %+.0f points (95 %% interval %+.0f to %+.0f, over patients)." % (
        100 * m["early"], 100 * m["control"], 100 * (m["early"] - m["control"]), *np.percentile(b, [2.5, 97.5]) * 100)]
    ok = m["early"] >= 0.5 and m["early"] - m["control"] >= 0.2
    L += ["Rule (written before the reading): early >= 50 %% and at least 20 points above control: **%s**." % ("met" if ok else "not met")]
    open(os.path.join(out, "reading_result.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    os.makedirs(os.path.join(out, "reading_solution"), exist_ok=True)
    for r in d[d.group == "early"].itertuples():
        m = next(x for x in (os.path.join(q, r.pair_id) for q in release_dirs) if os.path.exists(os.path.join(x, "lesion_instances.nii.gz")))
        tum = read(os.path.join(m, "lesion_instances.nii.gz")) == int(r.tumour_id)
        p = (int(r.z), int(r.y), int(r.x))
        left = sheet(read(os.path.join(aligned, r.pair_id, "prior_on_current.nii.gz")), p, "EARLIER scan, place %02d, your answer %s" % (r.number, r.answer))
        right = sheet(read(r_later(r.pair_id)), p, "LATER scan, green = the outlined new tumour", tum)
        both = Image.new("RGB", (left.size[0], 2 * left.size[1] + 10))
        both.paste(left, (0, 0)); both.paste(right, (0, left.size[1] + 10))
        both.save(os.path.join(out, "reading_solution", "place_%02d.png" % r.number))


def r_later(pair, _t={}):
    P = _t["P"]
    if "pairs" not in _t:
        _t["pairs"] = pd.read_csv(os.path.join(P, "outputs", "experiments", "EXP-011a", "pairs", "pairs.csv")).set_index("pair_id")
    q = _t["pairs"].loc[pair]
    return os.path.join(P, "processed", "cancerverse_%s" % q.version, "cases", q.current_scan, "image.nii.gz")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=["make", "result"])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--out", default=None)
    ap.add_argument("--n", type=int, default=30, help="early places (and as many controls)")
    a = ap.parse_args()
    E = os.path.join(a.project, "outputs", "experiments")
    out, aligned = a.out or os.path.join(E, "EXP-014"), os.path.join(E, "EXP-011a", "aligned")
    r_later.__defaults__[0]["P"] = a.project
    if a.what == "make":
        make(out, aligned, a.n)
    else:
        result(out, aligned, [os.path.join(E, "EXP-011a", "labels", "maps"), os.path.join(E, "EXP-012", "val_added", "cases"), os.path.join(E, "EXP-012", "train_added", "cases")])


if __name__ == "__main__":
    main()
