#!/usr/bin/env python3
"""EXP-013 test check, step 2: the finished judges score the test spots (nothing is trained, no tumour map is opened).

For every case of --spots (files made by make_spots.py, blind for the test sets): class probabilities at the finder's spots
and at the partner's marks, the mean over the given judges (--models; paper A: the five A_noown judges, paper B: B_noown).
Only judges without the own-liver references are accepted (the version fixed in the card, section 8).
Output (--out): spots/<case>.npy, marks_<partner>/<case>.npz (as judge.py writes them), DONE with the number of cases.
Usage: python -I judge_test.py --data A --spots <work/exp013/A_test> --models <run folder> ... --partners EXP-007b=<candidates>
       --out <folder> [--cases <list>]   (envs/totalseg, one GPU; ~1-2 s per case and judge)
"""
import argparse
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judge as J  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", required=True, choices=["A", "B"])
    ap.add_argument("--spots", required=True)
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--partners", nargs="+", required=True, help="<name>=<folder with candidate maps>")
    ap.add_argument("--cases", default=None, help="default: expected.txt in --spots")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cases = [l.strip() for l in open(a.cases or os.path.join(a.spots, "expected.txt")) if l.strip()]
    gone = [c for c in cases if not os.path.exists(os.path.join(a.spots, c + ".npz"))]
    if gone:
        sys.exit("STOP: %d of %d cases have no spot file (make_spots.py)" % (len(gone), len(cases)))
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    k, nets = J.CLASSES[a.data], []
    for m in a.models:
        s = torch.load(os.path.join(m, "model.pt"), map_location=dev, weights_only=True)
        if not os.path.exists(os.path.join(m, "DONE")) or (s["data"], s["variant"]) != (a.data, "noown"):
            sys.exit("STOP: %s is not a finished %s judge without own liver" % (os.path.basename(m), a.data))
        n = J.Judge(k).to(dev)
        n.load_state_dict(s["model"])
        nets.append(n.eval())
    partners = [q.split("=", 1) for q in a.partners]
    for d in ["spots"] + ["marks_" + n for n, _ in partners]:
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    print("%s: %d cases, %d judges, device %s" % (a.data, len(cases), len(nets), dev), flush=True)
    t0, n_marks = time.time(), {n: 0 for n, _ in partners}
    for i, name in enumerate(cases, 1):
        c = J.Case(os.path.join(a.spots, name + ".npz"))
        mean = lambda pts: np.mean([J.predict(n, c, pts, False, dev, k) for n in nets], 0)  # noqa: E731
        np.save(os.path.join(a.out, "spots", name + ".npy"), mean(c.spots[:, :3]))
        for p, folder in partners:
            ids, pts = J.marks_of(folder, name, c.offset)              # stops when the partner has no map of the case
            np.savez(os.path.join(a.out, "marks_" + p, name + ".npz"), ids=ids, prob=mean(pts))
            n_marks[p] += len(ids)
        if i % 50 == 0:
            print("  %d / %d, %.1f s per case" % (i, len(cases), (time.time() - t0) / i), flush=True)
    open(os.path.join(a.out, "DONE"), "w").write("%d cases\n" % len(cases))
    print("JUDGE DONE %s: %d cases; marks scored: %s" % (a.data, len(cases), ", ".join("%s %d" % q for q in n_marks.items())))


if __name__ == "__main__":
    main()
