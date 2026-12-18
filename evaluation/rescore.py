#!/usr/bin/env python3
"""Re-score saved experiment outputs with the current shared scorer and keep the earlier results (rule changes).

What: a scorer rule change (CLAUDE.md: "new version + re-score every model") must not need any new prediction. The
candidate maps, scores.csv and patient_scores.csv of every run are kept after its evaluation, so this script only
re-runs evaluation/scorer.py (and pictures.py) on them, exactly as the evaluation jobs did:
  * kind "standard" (nnunet_evaluate.sh, EXP-009 run.sh layout): pass marks chosen again on validation (lesion: best
    F1; patient: best specificity while flagging >= 95 % of cancer patients), then validation and test scored with
    them (bootstrap --bootstrap), pictures redrawn;
  * kind "cv" (nnunet_cv_evaluate.sh, EXP-007): the same with the pooled cross-validation set (split "cv") instead of
    validation;
  * kind "cancerverse" (EXP-008 evaluate_cancerverse.sh): no choice; the pass marks are copied from --pass-marks-from
    (the run whose validation chose them, already re-scored), then the main CancerVerse test set (cvtest_cases.txt)
    and the phase lists in --lists are scored and the main set's pictures redrawn;
  * "compare": evaluation/compare.py again for a group of runs (bootstrap 2000 over patients + McNemar).
Earlier results are moved, never deleted: <run>/<archive>/ (score_*, choose_on_*, pass_marks.json, pictures/<set>),
<card>/results/<archive>/ (the card's tables of this run) and <comparison>/<archive>/. A marker
<run>/RESCORE_<archive>_<kind>_DONE makes a rerun skip finished runs; an item already in the archive is not moved
again (a rerun after a failure overwrites only the new outputs).

Why: 14 Dec 2026 counting rule (scorer 1.3): lesion-level targets = malignant only, haemangioma neutral.

Usage (from the repo folder, envs/hope):
  python -I evaluation/rescore.py run --root R --run EXP-001 --kind standard --card experiments/EXP-001_... [--prefix ""]
  python -I evaluation/rescore.py run --root R --run EXP-008a --kind cancerverse --pass-marks-from EXP-005 --card ... --prefix EXP-008a_
  python -I evaluation/rescore.py compare --root R --exps EXP-001 EXP-005 EXP-006 --splits val test --out <dir> [--copy-to <dir>]
  python -I evaluation/rescore.py archive --root R --runs EXP-009a EXP-009b --items <names>   (before re-running a run script)
"""
import argparse
import csv
import glob
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = "scorer1.2"
CV_SUBSETS = ["pv_all", "arterial_late", "arterial_early", "non-contrast"]


def log(msg):
    print(msg, flush=True)


def py(script, *args):
    """Run an evaluation script with the same interpreter; stop with its error text on failure."""
    r = subprocess.run([sys.executable, "-I", "-u", os.path.join(HERE, script)] + [str(a) for a in args],
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.exit("%s failed: %s" % (script, r.stderr.strip()[-800:]))


def keep_old(path, archive_root, name=None):
    """Move path into archive_root (same name, or name) unless the archive already holds it."""
    dest = os.path.join(archive_root, name or os.path.basename(path))
    if os.path.lexists(path) and not os.path.lexists(dest):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.move(path, dest)
        return 1
    return 0


def choose_pass_marks(settings, out, rule_set, extra=None):
    """Pass marks from the scorer's suggestions on the choice set (same rules and fallbacks as the evaluation jobs)."""
    s = json.load(open(settings))
    t, p = s["best_f1_threshold"], s["patient_threshold_for_min_sensitivity"]
    note = []
    if t != t:
        t = 0.5
        note.append("no best-F1 threshold on %s: lesion pass mark 0.5" % rule_set)
    if p != p:
        p = 0.5
        note.append("patient threshold undefined on %s (one patient group empty): 0.5" % rule_set)
    d = {"lesion_threshold": t, "lesion_rule": "best F1 on %s" % rule_set, "patient_threshold": p,
         "patient_rule": "best specificity while flagging >= 95 % of cancer patients, on " + rule_set}
    d.update(extra or {})
    d.update({"scorer_version": s["scorer_version"], "notes": note})
    json.dump(d, open(out, "w"), indent=1)
    return t, p


def card_tables(src, card, prefix, name):
    """Copy one scored set's small tables into the card's results folder (names as the evaluation jobs write them)."""
    os.makedirs(os.path.join(card, "results"), exist_ok=True)
    for f in ("summary.md", "froc.csv", "settings.json"):
        shutil.copyfile(os.path.join(src, f), os.path.join(card, "results", "%s%s_%s" % (prefix, name, f)))
    lines = open(os.path.join(src, "metrics.csv")).read().split("\n")
    lines[0] = lines[0].replace("val_", name + "_")
    with open(os.path.join(card, "results", "%s%s_metrics.csv" % (prefix, name)), "w") as fh:
        fh.write("\n".join(lines))


def run(a):
    o = os.path.join(a.root, "outputs", "experiments", a.run)
    done = os.path.join(o, "RESCORE_%s_%s_DONE" % (a.archive, a.kind))
    if os.path.exists(done):
        log("%s %s: already re-scored, skipped" % (a.run, a.kind))
        return
    arc = os.path.join(o, a.archive)
    card_arc = os.path.join(a.card, "results", a.archive) if a.card else None
    pics = not a.no_pictures
    if a.kind in ("standard", "cv"):
        rel = a.release or os.path.join(a.root, "processed", "v1")
        choose = "val" if a.kind == "standard" else "cv"
        sets = [choose, "test"]
        for x in sets:
            if not os.path.exists(os.path.join(o, "candidates_%s" % x, "scores.csv")):
                sys.exit("STOP: %s has no saved candidates for %s" % (a.run, x))
        moved = sum(keep_old(os.path.join(o, p), arc) for p in ["choose_on_" + choose, "pass_marks.json"]
                    + ["score_" + x for x in sets])
        moved += sum(keep_old(os.path.join(o, "pictures", x), os.path.join(arc, "pictures")) for x in sets)
        if card_arc:
            names = ["%spass_marks.json" % a.prefix] + ["%s%s_%s" % (a.prefix, x, f) for x in sets
                                                         for f in ("summary.md", "froc.csv", "settings.json", "metrics.csv")]
            moved += sum(keep_old(os.path.join(a.card, "results", n), card_arc) for n in names)
        log("%s: %d earlier items kept in %s" % (a.run, moved, a.archive))
        py("scorer.py", "--release", rel, "--cases", os.path.join(o, "%s_cases.txt" % choose), "--pred",
           os.path.join(o, "candidates_" + choose), "--out", os.path.join(o, "choose_on_" + choose), "--bootstrap", 0)
        rule_set = "validation" if a.kind == "standard" else "the pooled cross-validation predictions"
        extra = {}
        old_pm = os.path.join(arc, "pass_marks.json")
        if os.path.exists(old_pm):   # keep run-specific fields (e.g. EXP-009's judge weight)
            extra = {k: v for k, v in json.load(open(old_pm)).items()
                     if k not in ("lesion_threshold", "lesion_rule", "patient_threshold", "patient_rule", "scorer_version", "notes")}
        t, p = choose_pass_marks(os.path.join(o, "choose_on_" + choose, "settings.json"), os.path.join(o, "pass_marks.json"),
                                 rule_set, extra)
        log("%s: pass marks chosen on %s: lesion %r, patient %r" % (a.run, choose, t, p))
        for x in sets:
            out = os.path.join(o, "score_" + x)
            py("scorer.py", "--release", rel, "--cases", os.path.join(o, "%s_cases.txt" % x), "--pred",
               os.path.join(o, "candidates_" + x), "--out", out, "--bootstrap", a.bootstrap, "--threshold", t,
               "--patient-threshold", p)
            log("%s %s: %s" % (a.run, x, open(os.path.join(out, "metrics.csv")).read().split("\n")[1]))
            if a.card:
                card_tables(out, a.card, a.prefix, x)
            if pics:
                py("pictures.py", "--release", rel, "--pred", os.path.join(o, "candidates_" + x), "--score", out,
                   "--out", os.path.join(o, "pictures", x))
        if a.card:
            shutil.copyfile(os.path.join(o, "pass_marks.json"), os.path.join(a.card, "results", "%spass_marks.json" % a.prefix))
    elif a.kind == "cancerverse":
        rel = a.release or os.path.join(a.root, "processed", "cancerverse_v1")
        lists = a.lists or os.path.join(a.root, "processed", "nnunet", "cancerverse_v1_test", "lists")
        src = os.path.join(a.root, "outputs", "experiments", a.pass_marks_from, "pass_marks.json")
        if not a.pass_marks_from or not os.path.exists(src):
            sys.exit("STOP: give --pass-marks-from <run> with a pass_marks.json")
        if json.load(open(src)).get("scorer_version", "")[:3] < a.expect_version:   # this rule or a later version
            sys.exit("STOP: the pass marks of %s are not from scorer %s yet" % (a.pass_marks_from, a.expect_version))
        if not os.path.exists(os.path.join(o, "candidates_cvtest", "scores.csv")):
            sys.exit("STOP: %s has no saved CancerVerse candidates" % a.run)
        sets = [("cvtest", os.path.join(o, "cvtest_cases.txt"))] + [
            ("cvtest_" + s, os.path.join(lists, s + ".txt")) for s in CV_SUBSETS]
        moved = sum(keep_old(os.path.join(o, "score_" + n), arc) for n, _ in sets)
        moved += keep_old(os.path.join(o, "pictures", "cvtest"), os.path.join(arc, "pictures"))
        own = os.path.join(o, "pass_marks.json")
        if os.path.exists(own) and not os.path.samefile(src, own):
            moved += keep_old(own, arc)
        if card_arc:
            names = ["%s%s_%s" % (a.prefix, n, f) for n, _ in sets for f in ("summary.md", "froc.csv", "settings.json", "metrics.csv")]
            if a.pass_marks_from != a.run:
                names.append("%spass_marks.json" % a.prefix)
            moved += sum(keep_old(os.path.join(a.card, "results", n), card_arc) for n in names)
        log("%s: %d earlier CancerVerse items kept in %s" % (a.run, moved, a.archive))
        if not (os.path.exists(own) and os.path.samefile(src, own)):
            shutil.copyfile(src, own)
        pm = json.load(open(own))
        t, p = pm["lesion_threshold"], pm["patient_threshold"]
        log("%s: pass marks of %s: lesion %r, patient %r" % (a.run, a.pass_marks_from, t, p))
        for n, cases in sets:
            if not os.path.exists(cases) or not open(cases).read().strip():
                log("skip %s (no scans)" % n)
                continue
            out = os.path.join(o, "score_" + n)
            py("scorer.py", "--release", rel, "--cases", cases, "--pred", os.path.join(o, "candidates_cvtest"), "--out", out,
               "--bootstrap", a.bootstrap, "--threshold", t, "--patient-threshold", p)
            log("%s %s: %s" % (a.run, n, open(os.path.join(out, "metrics.csv")).read().split("\n")[1]))
            if a.card:
                card_tables(out, a.card, a.prefix, n)
        if a.card:
            shutil.copyfile(own, os.path.join(a.card, "results", "%spass_marks.json" % a.prefix))
        if pics:
            py("pictures.py", "--release", rel, "--pred", os.path.join(o, "candidates_cvtest"), "--score",
               os.path.join(o, "score_cvtest"), "--out", os.path.join(o, "pictures", "cvtest"))
    open(done, "w").close()
    log("%s %s: re-scored" % (a.run, a.kind))


def compare(a):
    os.makedirs(a.out, exist_ok=True)
    marker = os.path.join(a.out, "RESCORE_%s_DONE" % a.archive)
    if os.path.exists(marker):
        log("compare %s: already redone, skipped" % " ".join(a.exps))
        return
    arc = os.path.join(a.out, a.archive)
    moved = sum(keep_old(f, arc) for f in sorted(glob.glob(os.path.join(a.out, "*")))
                if os.path.basename(f) != a.archive and not os.path.basename(f).startswith("RESCORE_"))
    names = a.copy_names or ["summary.md", "compare.csv", "mcnemar.csv"]
    if a.copy_to:
        moved += sum(keep_old(os.path.join(a.copy_to, n), os.path.join(a.copy_to, a.archive)) for n in names)
    log("compare %s: %d earlier files kept in %s" % (" ".join(a.exps), moved, a.archive))
    args = ["--root", a.root, "--exps"] + a.exps + ["--splits"] + a.splits + ["--out", a.out, "--bootstrap", a.bootstrap]
    if a.release:
        args += ["--release", a.release]
    py("compare.py", *args)
    if a.copy_to:
        os.makedirs(a.copy_to, exist_ok=True)
        for src, n in zip(["summary.md", "compare.csv", "mcnemar.csv"], names):
            shutil.copyfile(os.path.join(a.out, src), os.path.join(a.copy_to, n))
    open(marker, "w").close()
    log("compare %s (%s): redone" % (" ".join(a.exps), " ".join(a.splits)))


def archive(a):
    """Move named items of whole runs / folders into their archive before a run script recreates them."""
    for base in a.paths:
        n = sum(keep_old(os.path.join(base, i), os.path.join(base, a.archive)) for i in a.items)
        log("%s: %d earlier items kept in %s" % (os.path.basename(base.rstrip("/")) or base, n, a.archive))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--root", required=True, help="HOPE_ROOT (holds outputs/experiments, processed)")
    r.add_argument("--run", required=True)
    r.add_argument("--kind", choices=["standard", "cv", "cancerverse"], required=True)
    r.add_argument("--card", default="", help="experiment card folder (results/ tables are refreshed)")
    r.add_argument("--prefix", default="", help="file prefix of this run's tables in the card (e.g. EXP-007a_)")
    r.add_argument("--release", default="")
    r.add_argument("--lists", default="", help="cancerverse: phase lists folder")
    r.add_argument("--pass-marks-from", default="", help="cancerverse: run whose pass_marks.json is used")
    r.add_argument("--expect-version", default="1.3", help="cancerverse: the borrowed pass marks must be from this scorer")
    r.add_argument("--bootstrap", type=int, default=1000)
    r.add_argument("--archive", default=ARCHIVE)
    r.add_argument("--no-pictures", action="store_true")
    c = sub.add_parser("compare")
    c.add_argument("--root", required=True)
    c.add_argument("--exps", nargs="+", required=True)
    c.add_argument("--splits", nargs="+", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--release", default="")
    c.add_argument("--copy-to", default="", help="folder for the small tables (experiments/comparisons/... or a card)")
    c.add_argument("--copy-names", nargs=3, default=None, help="names for summary.md, compare.csv, mcnemar.csv there")
    c.add_argument("--bootstrap", type=int, default=2000)
    c.add_argument("--archive", default=ARCHIVE)
    v = sub.add_parser("archive")
    v.add_argument("--paths", nargs="+", required=True, help="folders whose items are archived")
    v.add_argument("--items", nargs="+", required=True)
    v.add_argument("--archive", default=ARCHIVE)
    a = ap.parse_args()
    {"run": run, "compare": compare, "archive": archive}[a.cmd](a)


if __name__ == "__main__":
    main()
