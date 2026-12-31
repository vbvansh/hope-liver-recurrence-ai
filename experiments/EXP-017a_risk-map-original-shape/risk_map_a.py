#!/usr/bin/env python3
"""EXP-017a: EXP-017 again with more patients and with the last scan in its ORIGINAL shape.

Why: in EXP-017 the last scan had been bent onto the new scan; the bending could give away where the later tumour is. Here the encoder reads
the last scan as it was taken. Only the places are carried back: every tumour centre of the new scan and every random liver place goes
through the stored alignment to its place on the last scan (Back, as in original_place.py; tumours and random places in the same way).
Depth, position in the liver and darkness are measured on the last scan, too. Distances to earlier cancer come from the memory map, as before.
Patients: the treated patients with a recurrence of every contrast phase (EXP-016a/cohort.py); first learning step as in EXP-017 (every
training pair of round 2 with a new tumour). Learning, methods, measures, settings: unchanged (risk_map.py).
Second table: only the tumours whose place was NOT already dark on the last scan (darker than 95 % of the random places of the same liver =
already dark, as in EXP-014): is it a prediction, or a tumour that was already there?
Usage: python -I risk_map_a.py features --project <HOPE_ROOT> --out <folder>      python -I risk_map_a.py learn --project ... --out ... --report <file.md>
"""
import csv
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "EXP-017_risk-map")), sys.path.insert(0, os.path.join(HERE, "..", "EXP-011_longitudinal-new-tumours"))
import risk_map as R  # noqa: E402
from original_place import Back  # noqa: E402


def cohort_file(a):
    return os.environ.get("COHORT_GROUP") or os.path.join(a.project, "outputs", "experiments", "cohort", "group.csv")


def groups(a):
    """recurrence = every "yes" pair of the treated patients; first = round 2's other training pairs with a new tumour"""
    with open(cohort_file(a), newline="") as f:
        out = {r["pair_id"]: (r["patient"], r["split"], "recurrence") for r in csv.DictReader(f) if r["answer"] == "yes"}
    held = {p for p, s, _ in out.values() if s != "train"}
    for k, v in R_groups(a).items():
        if v[2] == "first" and k not in out and v[0] not in held:
            out[k] = v
    return out


def features(a, dev):
    import blosc2
    import pandas as pd
    import SimpleITK as sitk
    from scipy import ndimage as nd
    E = os.path.join(a.project, "outputs", "experiments")
    os.makedirs(os.path.join(a.out, "features"), exist_ok=True)
    net = R.Encoder()
    w = torch.load(os.path.join(a.project, "checkpoints", "EXP-016-practice", "model.pt"), map_location="cpu", weights_only=True)
    net.load_state_dict({k[len("encoder."):]: v for k, v in w.items() if k.startswith("encoder.")})
    net.to(dev).eval()
    pairs = pd.read_csv(os.path.join(E, "round2", "pairs", "pairs.csv"), dtype=str, low_memory=False).set_index("pair_id")
    cache = os.environ.get("COHORT_CACHE") or os.path.join(E, "round2", "cache")
    todo = a.only if a.only else sorted(groups(a))
    print("%d pairs, last scan in its original shape" % len(todo), flush=True)
    t0, made, lost = time.time(), 0, 0
    for i, p in enumerate(todo, 1):
        f = os.path.join(a.out, "features", p + ".npz")
        if os.path.exists(f):
            continue
        r = pairs.loc[p]
        v = blosc2.open(os.path.join(cache, p + ".b2nd"), mode="r")[:]
        pts, owner, centre, radius, d = R.places(v, np.load(os.path.join(cache, p + ".npy")), np.random.default_rng([0, i]), a.random)
        case = lambda scan: os.path.join(a.project, "processed", "cancerverse_%s" % r.version, "cases", scan)  # noqa: E731
        grid = sitk.ImageFileReader()
        grid.SetFileName(os.path.join(case(r.current_scan), "image.nii.gz"))
        grid.ReadImageInformation()
        if grid.GetSize()[::-1] != v.shape[1:]:
            raise SystemExit("STOP: the cached scan and the case lie on different grids")
        mm = np.array(grid.GetOrigin()) + pts[:, ::-1] * np.array(grid.GetSpacing())           # LPS grids, no rotation
        back = Back(os.path.join(E, "EXP-011a", "aligned", p))(mm)
        img, liv = sitk.ReadImage(os.path.join(case(r.prior_scan), "image.nii.gz")), sitk.ReadImage(os.path.join(case(r.prior_scan), "liver.nii.gz"))
        hu, liver = sitk.GetArrayFromImage(img).astype(np.float32), sitk.GetArrayFromImage(liv) > 0
        q = ((back - np.array(img.GetOrigin())) / np.array(img.GetSpacing()))[:, ::-1]
        ok = ((q >= 0) & (q <= np.array(hu.shape) - 1)).all(1)
        lost += int((~ok & (centre == 1)).sum())
        q = np.clip(q, 0, np.array(hu.shape) - 1).astype(np.float32)
        small = np.round((np.clip(hu, -200, 200) + 200) * (255 / 400)).astype(np.uint8)
        x = R.read(net, np.stack([small, small]), q, dev, a.batch)                                  # read() takes channel 1
        box = np.argwhere(liver)
        lo, hi = box.min(0), box.max(0) + 1
        cut = tuple(slice(max(l - 1, 0), h + 1) for l, h in zip(lo, hi))
        depth = nd.distance_transform_edt(liver[cut][::2, ::2, ::2]) * 2
        k = np.clip((q - [s.start for s in cut]).astype(int) // 2, 0, np.array(depth.shape) - 1)
        d["depth"] = depth[tuple(k.T)]
        for j, name in enumerate(("rz", "ry", "rx")):
            d[name] = (q[:, j] - lo[j]) / (hi[j] - lo[j])
        d["dark"] = nd.uniform_filter(np.clip(hu, -200, 200), 5)[tuple(np.round(q).astype(int).T)] - np.median(hu[liver])
        if not np.isfinite(x).all():
            raise SystemExit("STOP: values that are not numbers (pair %d of the list)" % i)
        keep = {n: val[ok] for n, val in d.items()}
        with open(f + ".part", "wb") as h:
            np.savez(h, x=x[ok], owner=owner[ok], centre=centre[ok], radius=radius[ok], **keep)
        os.replace(f + ".part", f)
        made += 1
        if made % 50 == 0:
            print("  %d / %d pairs, %.1f min" % (i, len(todo), (time.time() - t0) / 60), flush=True)
    print("features ready: %d pairs, %d made now, %d tumours outside the last scan left out, %.1f min" % (len(todo), made, lost, (time.time() - t0) / 60), flush=True)


def measure(d, s):
    """as in risk_map.py, and: was the place already dark?"""
    rnd = d["owner"] < 0
    limit = np.quantile(d["dark"][rnd], 0.05)
    return [r + (bool(d["dark"][i] < limit),) for r, i in zip(R_measure(d, s), np.flatnonzero(d["centre"] == 1))]


def report(a, rows):
    main_file, folder = a.report, a.out
    R_report(a, rows)
    first = open(os.path.join(folder, "summary.md")).read()
    rest = [r for r in rows if not r[8]]
    a.report = ""
    R_report(a, rest)
    second = open(os.path.join(folder, "summary.md")).read()
    n = sum(r[4] == "rule" for r in rows)
    table = os.path.join(folder, "per_tumour.csv")
    body = open(table).read()
    with open(table, "w") as h:
        h.write(body.replace("local\n", "local,already_dark\n", 1))
    dark = sum(r[8] for r in rows if r[4] == "rule")
    text = (first.replace("# EXP-017:", "# EXP-017a (last scan in its original shape, every contrast phase):") + "\n---\n\n# Only tumours whose place was not already dark\n\n"
            + "%d of %d tumour centres were already dark on the last scan (chance: 5 %%); they are left out here.\n" % (dark, n) + "\n".join(second.split("\n")[3:]))
    for f in (os.path.join(folder, "summary.md"), main_file):
        if f:
            with open(f, "w") as h:
                h.write(text)
    print(text)


R_groups, R_measure, R_report = R.groups, R.measure, R.report
R.groups, R.measure, R.report, R.features = groups, measure, report, features
if __name__ == "__main__":
    R.main()
