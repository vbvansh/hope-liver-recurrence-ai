#!/usr/bin/env python3
"""The folder of the comparative study: <HOPE_ROOT>/comparative_study/, one folder per method and one README that explains everything.

Can be run at any time, also while methods are still training; it only adds what is there and never deletes anything:
  README.md            the whole study in simple words, state of every method, result tables
  results/             one table and one figure for all methods
  <method>/            README.md, performance.md, figures/, and links: predictions_test, predictions_validation, scores, model
Large files are links to where the jobs wrote them, so nothing is stored twice. Pictures of patients are made by study.sh.
Steps: build   (default) folders, tables, figures       runs    prints "<run>=<name>" of every scored method, ours first (for summarise.py)
       view    <run> <folder>: the scorer's files of the recurrence patients only, in the layout pair_pictures.py reads
Usage: python -I build_study.py build --project <HOPE_ROOT>
"""
import argparse
import csv
import glob
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "EXP-016_searcher"))
import summarise as Z  # noqa: E402
import scorer as S  # noqa: E402  (summarise.py adds evaluation/ to the path)

OURS = dict(folder="EXP-016_ours", name="EXP-016 (ours)", run="EXP-016-new", kind="our method", code="our own", source="experiments/EXP-016_searcher/README.md",
            how="Looks for new tumours in the whole liver. One encoder reads both scans, every place is compared with its neighbourhood on the last scan, and a memory map says where cancer was on ANY earlier scan.",
            same="-", state="")
METHODS = [
    dict(folder="nnU-Net", name="nnU-Net", run="EXP-016-nnunet", kind="baseline (the standard network)", code="public, the original program",
         source="Isensee et al., Nature Methods 2021, github.com/MIC-DKFZ/nnUNet",
         how="The standard network for medical images. It gets the new scan and the last scan as two pictures and outlines new tumours and tumours that were already there.",
         same="Original program, version ResEnc M, nothing changed.", state="not started"),
    dict(folder="Difference_Weighting", name="Difference Weighting", run="EXP-016-pub-DiffWeighting", kind="published method", code="public (Apache-2.0)",
         source="Rokuss, Kirchhoff et al., 2024, arXiv 2409.13416, github.com/MIC-DKFZ/Longitudinal-Difference-Weighting",
         how="One encoder reads both scans. At every level it subtracts: new scan minus last scan. Places that changed get another weight.",
         same="The subtract-and-weight block was compared with the authors' code line by line. Different: nnU-Net ResEnc M around it; marks new and already-there tumours instead of all lesions; liver CT instead of brain MRI.",
         state="not started"),
    dict(folder="CoactSeg", name="CoactSeg", run="EXP-016-pub-CoactSeg", kind="published method", code="public (MIT)", source="Wu et al., MICCAI 2023, github.com/ycwu1997/CoactSeg",
         how="Gets the new scan, the last scan and their difference, and gives three answers: all lesions then, all lesions now, new lesions.",
         same="Made for new lesions between two scans, on brain MRI.", state="on hold (Vansh, 31 Dec 2026)"),
    dict(folder="LiFE-Net", name="LiFE-Net (re-implemented)", run="EXP-016-pub-LiFENet", kind="published method", code="not public",
         source="Yassine et al., PMLR 301, github.com/walid-yassine/LiFE-Net (no code in it, checked 31 Dec 2026)",
         how="A separate encoder for each scan; their results are joined with attention. The outlines of the last scan are an extra input.",
         same="Re-implemented from the full paper (section 2, appendix B). Different: real instead of made-up tumours; nnU-Net's training; the outlines of the last scan are drawn by people.",
         state="waiting: ask the authors for the code"),
    dict(folder="SimU-Net", name="SimU-Net (re-implemented)", run="EXP-016-pub-SimUNet", kind="published method", code="not public",
         source="Szeskin et al., Medical Image Analysis 2023, doi 10.1016/j.media.2022.102675",
         how="Both scans go as two pictures into one network whose blocks repeat their own calculation (R2U-Net).",
         same="Re-implemented from the abstract, a later paper of the authors and public R2U-Net code. The full paper has not been read yet.",
         state="waiting: read the full paper, ask the authors"),
    dict(folder="Auto-MBT", name="Auto-MBT (re-implemented)", run="EXP-016-pub-AutoMBT", kind="published method", code="not public",
         source="Karunanayake et al., European Radiology Experimental 2026, PMC13369105",
         how="Finds the tumours on each scan separately, then matches them. A tumour without a partner on the last scan is new.",
         same="All formulas are in the supplement. The matching step is not written yet; the tumour finder in front of it is nnU-Net.",
         state="waiting: matching step not written"),
]
EXTRA = dict(name="nnU-Net + our memory map", run="EXP-016-nnunet-map")                 # test of track 3, a row in the tables, no folder
INK, SOFT, GRID, BLUE, ORANGE, GREY = "#1b1b1b", "#5f5f5f", "#e4e4e4", "#257de0", "#f47230", "#a9adb2"


def write(path, text):
    with open(path + ".part", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(path + ".part", path)


def link(target, name):
    if os.path.exists(target) and not os.path.lexists(name):
        os.symlink(os.path.relpath(os.path.realpath(target), os.path.realpath(os.path.dirname(name))), name)


def paths(a, m):
    E = os.path.join(a.project, "outputs", "experiments")
    return dict(eval=os.path.join(E, "round2", "eval", m["run"]), out=os.path.join(E, m["run"]), model=os.path.join(a.project, "checkpoints", m["run"]))


def scored(a, m):
    return os.path.exists(os.path.join(paths(a, m)["eval"], "SCORED"))


def training_log(a, run):
    """(epochs, overlap with new tumours on validation patients, smoothed) of an nnU-Net training"""
    text = "".join(open(f, errors="ignore").read() for f in sorted(glob.glob(os.path.join(a.project, "checkpoints", run, "nnUNet_results", "*", "*", "fold_0", "training_log_*.txt"))))
    d = np.array([float(x) for x in re.findall(r"Pseudo dice \[np\.float32\(([\d.naninf]+)\)", text)])
    if len(d) < 2:
        return None
    k, y = min(25, len(d)), np.nan_to_num(d)
    s = np.convolve(np.pad(y, (k - 1, 0), mode="edge"), np.ones(k) / k, "valid")
    return np.arange(1, len(d) + 1), s


def state(a, m):
    p = paths(a, m)
    if scored(a, m):
        return "done: trained, predicted and scored"
    if os.path.exists(os.path.join(p["out"], "CAND_DONE")):
        return "trained and predicted, not scored yet"
    if os.path.isdir(p["model"]):
        t = training_log(a, m["run"])
        return "training, epoch %d of 1,000" % len(t[0]) if t else "training has started"
    return m["state"]


# ---------------------------------------------------------------- figures
def axes(plt, n, size, **kw):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
    f, ax = plt.subplots(1, n, figsize=size, squeeze=False, **kw)
    for x in ax[0]:
        for s in ("top", "right", "left"):
            x.spines[s].set_visible(False)
        x.spines["bottom"].set_color(GRID)
        x.tick_params(length=0)
        x.set_axisbelow(True)
    return f, ax[0]


def froc(a, m, split, man, ids):
    """share of returning tumours found at every number of false alarms per pair; liver cancer before, last scan clean"""
    data, _ = Z.load(paths(a, m)["eval"], split, man)
    d = [data[c] for c in ids]
    fp = np.sort([s for x in d for s, st in x["cands"] if st not in ("TP", "neutral")])[::-1]
    hit = np.sort([sc for x in d for _, sc in x["lesions"] if sc is not None])[::-1]
    n = sum(len(x["lesions"]) for x in d)
    t = np.unique(np.concatenate([fp, hit]))[::-1]
    return np.searchsorted(-fp, -t, "right") / len(d), np.searchsorted(-hit, -t, "right") / n


def figure_froc(a, plt, m, man, file):
    f, ax = axes(plt, 2, (9.6, 4.2), sharey=True)
    for x, (split, title) in zip(ax, (("val", "Validation patients"), ("test", "Test patients"))):
        ids = Z.ids(os.path.join(a.project, "outputs", "experiments", "round2", "release", "lists", "answer_%s.txt" % split))
        for k, colour in ((m, ORANGE), (OURS, BLUE)):
            u, v = froc(a, k, split, man, ids)
            x.step(np.append(u, max(u[-1], 8)), np.append(v, v[-1]), where="post", color=colour, lw=2, label=k["name"])
        x.set_xscale("log"), x.set_xlim(0.1, 8), x.set_ylim(0, 1)
        x.set_xticks([0.125, 0.25, 0.5, 1, 2, 4, 8]), x.set_xticklabels(["1/8", "1/4", "1/2", "1", "2", "4", "8"]), x.minorticks_off()
        x.grid(axis="y", color=GRID, lw=0.8)
        x.set_title("%s (%d scan pairs)" % (title, len(ids)), loc="left", fontsize=11, color=INK), x.set_xlabel("False alarms per scan pair")
    ax[0].set_ylabel("Share of new tumours found")
    ax[0].legend(frameon=False, loc="upper left")
    f.suptitle("Liver cancer before, last scan clean: higher is better", x=0.01, ha="left", fontsize=13, fontweight="bold")
    f.tight_layout(), f.savefig(file, dpi=150), plt.close(f)


def figure_training(a, plt, m, file):
    t = training_log(a, m["run"])
    if not t:
        return
    f, (x,) = axes(plt, 1, (7.6, 4))
    base = METHODS[0]
    b = training_log(a, base["run"]) if m["run"] != base["run"] else None
    if b:
        x.plot(*b, color=GREY, lw=2, label="nnU-Net, for comparison")
    x.plot(*t, color=ORANGE, lw=2, label=m["name"])
    x.set_xlim(0, 1000), x.set_ylim(0, max(0.7, t[1].max() * 1.1)), x.grid(axis="y", color=GRID, lw=0.8)
    x.set_xlabel("Epoch"), x.set_ylabel("Overlap with new tumours")
    x.set_title("Does it learn? Validation patients during the training", loc="left", fontsize=12, fontweight="bold", color=INK)
    if b:
        x.legend(frameon=False, loc="lower right")
    f.tight_layout(), f.savefig(file, dpi=150), plt.close(f)


def figure_all(plt, rows, order, file):
    f, ax = axes(plt, 2, (10, 1.4 + 0.62 * len(order)), sharey=True)
    for x, (group, key, title) in zip(ax, (("answer", "froc_all", "Finding the tumours (FROC mean)"), ("answer", "auroc", "Is the cancer back? (AUROC)"))):
        for i, m in enumerate(order):
            for split, colour, dy in (("test", BLUE if m["run"] == OURS["run"] else GREY, 0.0),):
                v = float(rows[(m["run"], split, group)][key])
                x.barh(i + dy, v, 0.5, color=colour)
                x.text(v + 0.012, i + dy, "%.3f" % v, va="center", color=INK, fontsize=10)
        x.set_xlim(0, 1), x.set_xticks([0, 0.5, 1]), x.grid(axis="x", color=GRID, lw=0.8)
        x.set_title(title, loc="left", fontsize=11, color=INK)
    ax[0].set_yticks(range(len(order))), ax[0].set_yticklabels([m["name"] for m in order], color=INK), ax[0].invert_yaxis()
    f.suptitle("Test patients with liver cancer before and a clean last scan: higher is better", x=0.01, ha="left", fontsize=13, fontweight="bold")
    f.tight_layout(), f.savefig(file, dpi=150), plt.close(f)


# ---------------------------------------------------------------- text
def num(x):
    return "%.3f" % float(x) if x not in ("", "nan", None) else "–"


def tables(rows, diffs, order):
    L = []
    for split, title in (("test", "Test patients"), ("val", "Validation patients")):
        r = q = rows[(OURS["run"], split, "answer")]
        L += ["### %s" % title, "", "**Where is it?** %s scan pairs of patients who had liver cancer before and whose last scan was clean, %s returning tumours" % (r["pairs"], r["tumours"]), "",
              "| Method | FROC mean | Tumours found | Local | Elsewhere | False alarms per scan pair | Difference to EXP-016, FROC mean (95 % interval) |", "|---|---|---|---|---|---|---|"]
        for m in order:
            v, d = rows[(m["run"], split, "answer")], diffs.get((m["run"], split, "answer", "froc_mean_all"))
            L.append("| %s | %s | %s of %s | %s of %s | %s of %s | %.2f | %s |" % (m["name"], num(v["froc_all"]), v["found"], v["tumours"], v["local"], v["local_n"], v["elsewhere"], v["elsewhere_n"],
                                                                              float(v["fp_per_pair"]), "%+.3f (%+.3f to %+.3f)" % d if d else "–"))
        L += ["", "**Is it back?** %s scan pairs yes, %s no" % (q["n_yes"], q["n_no"]), "", "| Method | AUROC | Right \"yes\" | Right \"no\" | Difference to EXP-016, AUROC (95 % interval) |", "|---|---|---|---|---|"]
        for m in order:
            v, d = rows[(m["run"], split, "answer")], diffs.get((m["run"], split, "answer", "patient_auroc"))
            L.append("| %s | %s | %s of %s | %s of %s | %s |" % (m["name"], num(v["auroc"]), v["right_yes"], v["n_yes"], v["right_no"], v["n_no"], "%+.3f (%+.3f to %+.3f)" % d if d else "–"))
        w = rows[(OURS["run"], split, "recurrence")]
        L += ["", "**Wider group (the main table until 31 Dec 2026):** new tumours after treatment, also when an old tumour is still visible; %s scan pairs, %s new tumours" % (w["pairs"], w["tumours"]), "",
              "| Method | FROC mean | Tumours found | False alarms per scan pair | Difference to EXP-016, FROC mean (95 % interval) |", "|---|---|---|---|---|"]
        for m in order:
            v, d = rows[(m["run"], split, "recurrence")], diffs.get((m["run"], split, "recurrence", "froc_mean_all"))
            L.append("| %s | %s | %s of %s | %.2f | %s |" % (m["name"], num(v["froc_all"]), v["found"], v["tumours"], float(v["fp_per_pair"]), "%+.3f (%+.3f to %+.3f)" % d if d else "–"))
        L += ["", "**All new tumours, not only recurrences**", "", "| Method | FROC mean | Tumours found | False alarms per scan pair | Clean scan pairs with a false alarm |", "|---|---|---|---|---|"]
        for m in order:
            v, c = rows[(m["run"], split, "all")], rows[(m["run"], split, "clean")]
            L.append("| %s | %s | %s of %s | %.2f | %s of %s |" % (m["name"], num(v["froc_all"]), v["found"], v["tumours"], float(v["fp_per_pair"]), c["pairs_with_fp"], c["pairs"]))
        L.append("")
    return L


README = """# Comparative study of paper B: is EXP-016 better than other methods?

Made by `experiments/TRACK-1_comparison-and-ablation/build_study.py`; run it again to refresh this page. **Contains pictures and files of patients: stays inside the team, never into git.**

## 1. The question

A patient was treated for liver cancer. Is the cancer back on today's CT scan, and where? Every method gets the same patients. Which one finds the recurrences best?

## 2. The same rules for every method

| | |
|---|---|
| Data | CancerVerse only: 1,685 scan pairs for training, 263 for validation, 488 for the test. A pair = today's scan and the last scan of the same patient, laid on top of each other |
| Training | every method learns from the same pairs. The published methods are trained exactly like nnU-Net, only the network differs. EXP-016 has its own training (its card) |
| Fairness | EXP-016 also gets the memory map, made from outlines that people drew on the earlier scans. The baseline and the published methods do not get it; the paper must say this |
| Settings | chosen on validation patients only |
| Counting | one program for all (`evaluation/scorer.py`); a mark must overlap the tumour; a mark on an old tumour is a false alarm |
| **Recurrence** (Vansh, 31 Dec 2026) | the patient had liver cancer before, the last scan was clean, and today there is a new tumour. Liver cancer = every tumour outlined in the liver, primary cancer and metastases |
| Main result | patients with liver cancer before and a clean last scan: is it back, and where? False alarms on their clean scans count too |
| So far | every method was trained once |

## 3. The methods and their state

{state}

**Extra row in the tables:** "nnU-Net + our memory map" is a test of track 3 (`experiments/TRACK-3_small-tests/`). It shows what the memory map does inside a standard network. It is not a published method.

## 4. Results

{results}

## 5. What the words mean

| Word | Meaning |
|---|---|
| Baseline | a method we compare with; often the simple or standard one. Here: nnU-Net |
| Comparative methods | all methods we compare with: the baseline and the published ones |
| FROC mean | share of tumours found, averaged over few to many false alarms (1/8 to 8 per scan pair). 1.0 is perfect |
| AUROC | how well "back" and "not back" are told apart. 0.5 = guessing, 1.0 = perfect |
| Local / elsewhere | the new tumour is at most 10 mm from the original place / farther away |
| 95 % interval | the true difference probably lies in here. If 0 is inside, the difference is not proven |
| Re-implemented | the authors published no code; we wrote it from their paper |

## 6. What is in this folder

| Folder or file | Content |
|---|---|
| `README.md` | this page |
| `results/` | `comparison.md`, `comparison.csv`, `comparison.png`: all methods next to each other |
| `<method>/README.md` | what the method does, where our code comes from, its state |
| `<method>/performance.md` | all numbers of this method |
| `<method>/figures/` | `training_curve.png`, `found_vs_false_alarms.png`, `patients_test/` and `patients_validation/` (pictures: found, missed, false alarms, next to EXP-016) |
| `<method>/predictions_test`, `predictions_validation` | the marks of the method on every scan pair and their scores (links) |
| `<method>/scores` | the scorer's own tables (link) |
| `<method>/model` | the trained network (link) |

Links point to where the jobs wrote the files; deleting the original also removes them here.

## 7. Refresh

```
qsub -N hope_study experiments/TRACK-1_comparison-and-ablation/study.sh
```
"""


def build(a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    root = os.path.join(a.project, "comparative_study")
    os.makedirs(os.path.join(root, "results"), exist_ok=True)
    table = os.path.join(a.project, "outputs", "experiments", "round2", "eval", "tables", "comparison")
    rows, diffs, order, L = {}, {}, [], []
    if os.path.exists(os.path.join(table, "results.csv")):
        for r in Z.read(os.path.join(table, "results.csv")):
            if r["measure"]:
                diffs[(r["run"], r["split"], r["group"], r["measure"])] = tuple(float(r[k]) for k in ("difference", "low", "high"))
            else:
                rows[(r["run"], r["split"], r["group"])] = r
        order = [m for m in [OURS] + METHODS + [EXTRA] if (m["run"], "test", "recurrence") in rows]
        L = tables(rows, diffs, order)
        write(os.path.join(root, "results", "comparison.md"), "# All methods next to each other\n\n" + "\n".join(L) + "\n")
        with open(os.path.join(table, "results.csv")) as f:
            write(os.path.join(root, "results", "comparison.csv"), f.read())
        figure_all(plt, rows, order, os.path.join(root, "results", "comparison.png"))
    man = {r["case_id"]: r["diagnosis"] for r in Z.read(os.path.join(a.project, "outputs", "experiments", "round2", "release", "manifest.csv"))}
    S_rows = ["| Folder | Kind | Code of the authors | State |", "|---|---|---|---|"]
    for m in [OURS] + METHODS:
        d, p, s = os.path.join(root, m["folder"]), paths(a, m), state(a, m)
        os.makedirs(d, exist_ok=True)
        S_rows.append("| `%s/` | %s | %s | %s |" % (m["folder"], m["kind"], m["code"], s))
        T = ["# %s" % m["name"], "", "| | |", "|---|---|", "| Kind | %s |" % m["kind"], "| How it works | %s |" % m["how"], "| Source | %s |" % m["source"], "| Code of the authors | %s |" % m["code"],
             "| Our version | %s |" % m["same"], "| Data | CancerVerse only, the same scan pairs as every other method |", "| State | %s |" % s, ""]
        if scored(a, m) and any(x["run"] == m["run"] for x in order):
            T += ["Numbers: `performance.md`. Pictures: `figures/`.", ""]
            write(os.path.join(d, "performance.md"), "# Performance of %s\n\n" % m["name"] + "\n".join(tables(rows, diffs, [m] if m is OURS else [m, OURS])) + "\n")
        write(os.path.join(d, "README.md"), "\n".join(T))
        if os.path.isdir(p["model"]) or scored(a, m):
            os.makedirs(os.path.join(d, "figures"), exist_ok=True)
            for t, n in ((os.path.join(p["out"], "cand_test"), "predictions_test"), (os.path.join(p["out"], "cand_val"), "predictions_validation"), (p["eval"], "scores"), (p["model"], "model")):
                link(t, os.path.join(d, n))
            if m is not OURS:
                figure_training(a, plt, m, os.path.join(d, "figures", "training_curve.png"))
        if scored(a, m) and m is not OURS and scored(a, OURS):
            figure_froc(a, plt, m, man, os.path.join(d, "figures", "found_vs_false_alarms.png"))
        print("%-22s %s" % (m["folder"], s))
    results = "\n".join(L) if L else "No method has been scored yet."
    if L:
        results = "![All methods](results/comparison.png)\n\n" + results
    write(os.path.join(root, "README.md"), README.format(state="\n".join(S_rows), results=results))


def view(a):
    """The scorer's files of the recurrence patients (recurrence group and "is it back?" pairs) in the layout of pair_pictures.py"""
    run, out = a.args
    E = os.path.join(a.project, "outputs", "experiments")
    src, dst = os.path.join(E, "round2", "eval", run), os.path.join(out, "outputs", "experiments", run)
    os.makedirs(dst, exist_ok=True)
    with open(os.path.join(src, "pass_marks.json")) as f:
        write(os.path.join(dst, "pass_marks.json"), f.read())
    for split in ("val", "test"):
        keep = {c for g in ("recurrence", "answer") for c in Z.ids(os.path.join(E, "round2", "release", "lists", "%s_%s.txt" % (g, split)))}
        write(os.path.join(dst, split + "_cases.txt"), "\n".join(sorted(keep)) + "\n")
        os.makedirs(os.path.join(dst, "score_" + split), exist_ok=True)
        for name in ("lesions.csv", "candidates.csv"):
            with open(os.path.join(src, "score_" + split, name), newline="") as f:
                r = csv.DictReader(f)
                q = [x for x in r if x["case_id"] in keep]
            with open(os.path.join(dst, "score_" + split, name), "w", newline="") as f:
                w = csv.DictWriter(f, r.fieldnames, lineterminator="\n")
                w.writeheader(), w.writerows(q)
        link(os.path.join(E, run, "cand_" + split), os.path.join(dst, "candidates_" + split))
    print("%s: files of the recurrence patients ready" % run)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", nargs="?", default="build", choices=["build", "runs", "view"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--project", required=True)
    a = ap.parse_args()
    if a.what == "runs":
        print("\n".join("%s=%s" % (m["run"], m["name"]) for m in [OURS] + METHODS + [EXTRA] if scored(a, m)))
    elif a.what == "view":
        view(a)
    else:
        build(a)


if __name__ == "__main__":
    main()
