#!/usr/bin/env python3
"""EXP-011b: give model B (later + aligned earlier scan, 2 channels) exactly model A's set-up (later scan, 1 channel).

What: reads A's and B's nnU-Net plans (both made by nnUNetPlannerResEncM from their own fingerprints) and rewrites B's
plans so that its training configuration (default 3d_fullres) is A's configuration (patch size, batch size, spacing,
network architecture, resampling, ...) except the per-channel intensity normalisation, which stays B's own (two
channels, each with its CT statistics in B's foreground_intensity_properties_per_channel). The original B plans are
kept next to it as <plans>.planned_by_nnunet.json.
Why: decision C4 (16 Dec 2026): the only difference between A and B must be the extra input channel. nnU-Net builds
the network's input layer from the number of channels at training time, so A's architecture works for B unchanged.
Checks (stops with an error): both plans have the configuration; B has more normalisation entries (channels) than A; A and B were
planned on the same image orientation (transpose_forward / transpose_backward); after the rewrite B's configuration
differs from A's only in normalization_schemes / use_mask_for_norm. Rerunning starts again from the kept original.
Usage: python3 harmonise_plans.py <A plans.json> <B plans.json> [configuration]
"""
import json
import os
import shutil
import sys

KEEP_FROM_B = ("normalization_schemes", "use_mask_for_norm")


def harmonise(a, b, config="3d_fullres"):
    if config not in a.get("configurations", {}) or config not in b.get("configurations", {}):
        raise SystemExit("STOP: configuration %s missing in one of the plans" % config)
    ca, cb = a["configurations"][config], b["configurations"][config]
    if len(ca["normalization_schemes"]) >= len(cb["normalization_schemes"]):   # EXP-011b: 1 and 2, EXP-016: 2 and 4
        raise SystemExit("STOP: expected fewer channels in A than in B, found %d and %d" % (
            len(ca["normalization_schemes"]), len(cb["normalization_schemes"])))
    for k in ("transpose_forward", "transpose_backward"):
        if a.get(k) != b.get(k):
            raise SystemExit("STOP: %s differs between A (%s) and B (%s)" % (k, a.get(k), b.get(k)))
    new = json.loads(json.dumps(ca))
    for k in KEEP_FROM_B:
        new[k] = cb[k]
    out = json.loads(json.dumps(b))
    out["configurations"][config] = new
    diff = sorted(k for k in set(ca) | set(new) if ca.get(k) != new.get(k))
    if not set(diff) <= set(KEEP_FROM_B):
        raise SystemExit("STOP: B's configuration still differs from A's in %s" % diff)
    return out, diff


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    pa, pb = sys.argv[1], sys.argv[2]
    config = sys.argv[3] if len(sys.argv) > 3 else "3d_fullres"
    orig = pb[:-5] + ".planned_by_nnunet.json"
    if not os.path.exists(orig):
        shutil.copy2(pb, orig)
    a, b = json.load(open(pa)), json.load(open(orig))
    out, diff = harmonise(a, b, config)
    part = pb + ".part%d" % os.getpid()
    with open(part, "w") as f:
        json.dump(out, f, indent=2)
    os.replace(part, pb)
    ca = a["configurations"][config]
    print("B's %s = A's (patch %s, batch %s, spacing %s, network %s); B keeps its own %s" % (
        config, ca["patch_size"], ca["batch_size"], ca["spacing"], ca["architecture"]["network_class_name"].split(".")[-1],
        " / ".join(diff) or "nothing (identical)"))
    fa, fb = a["foreground_intensity_properties_per_channel"], b["foreground_intensity_properties_per_channel"]
    for k in sorted(fb):
        src = "later scan" if k == "0" else "aligned earlier scan"
        print("  B channel %s (%s): median %.0f HU, 0.5-99.5 %% %.0f to %.0f%s" % (
            k, src, fb[k]["median"], fb[k]["percentile_00_5"], fb[k]["percentile_99_5"],
            (" (A channel 0: median %.0f)" % fa["0"]["median"]) if k == "0" else ""))


if __name__ == "__main__":
    main()
