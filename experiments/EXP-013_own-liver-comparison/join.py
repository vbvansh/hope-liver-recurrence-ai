#!/usr/bin/env python3
"""EXP-013 step 3: from the judge's scores to answers the shared scorer can score, alone and together with nnU-Net.

Methods (one candidate folder each: <case>_candidates.nii.gz, scores.csv, patient_scores.csv):
  judge_<variant>     the judge alone: its best spots, drawn as balls of the blob's size; touching spots that the judge
                      also calls tumour become ONE mark (a large tumour holds many spots), other spots inside a better one
                      are dropped
  joined_<variant>    nnU-Net's marks + the judge's spots on places nnU-Net did not mark, one common score. A place is
                      marked when the spot's centre lies in a mark or its ball overlaps one by IoU >= 0.1; a spot that
                      only touches a mark stays, and the common score knows the touching mark's score (a strong
                      neighbour usually is the same tumour)
  rescored_<variant>  nnU-Net's marks only, with the common score (control: how much comes from the NEW spots?)
The common score is a logistic regression (nnU-Net's score, the judge's probabilities, "marked by nnU-Net or not"). It is cross-fitted: the patients are in five groups, and each group's scores come from
a regression fitted on the other four. A: the five groups are the cross-validation groups, so neither nnU-Net, nor the
judge, nor the regression has seen the patient it scores. B: five random groups of the validation patients (seed 0).
For the fit a mark counts as right when the shared scorer called it a hit, and a new spot when its drawn mark meets the
same rule (IoU >= 0.1 with a target nnU-Net did not hit); neutral ones are left out. The patient score is nnU-Net's own for joined / rescored (the judge does not decide on patients here).
Final numbers come from evaluation/scorer.py only.
Test check (card section 8), two extra modes:
  --freeze <json>   development cases: ONE regression fitted on all of them, written to a file; nothing else is made
  --frozen <json>   test cases: that regression applied unchanged; the tumour maps are never opened. The judge's scores come
                    from judge_test.py (--judge-scores); only joined_<variant> is made
Usage: python -I join.py --data A --partner EXP-007b --partner-dir <candidates> --partner-score <score folder of the
       scorer> --cases <list> --release <release> --variants full noown --out <folder> [--workers 4]
"""
import argparse
import csv
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import SimpleITK as sitk
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from spots import GROW, ball  # noqa: E402
TOP = 40                     # marks kept per case (FROC ends at 8 false alarms per case)


def logit(p):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def group_spots(xyz, r, score, top):
    """Highest score first. A spot that touches an accepted mark and is itself called tumour (score >= 0.5 and at least
    half of the mark's best) joins it; another spot whose centre lies inside an accepted spot is dropped; the rest open
    new marks. Returns lists of spot numbers, the best one first."""
    marks = []
    for i in np.argsort(-score, kind="stable"):
        d = [np.sqrt(((xyz[g] - xyz[i]) ** 2).sum(1)) for g in marks]
        touch = [k for k, g in enumerate(marks) if (d[k] <= 0.9 * GROW * (r[g] + r[i])).any()]
        inside = any((d[k] <= np.maximum(r[g], r[i])).any() for k, g in enumerate(marks))
        if touch and score[i] >= 0.5 and score[i] >= 0.5 * score[marks[touch[0]][0]]:
            marks[touch[0]].append(int(i))
        elif not inside:
            if len(marks) == top:
                break
            marks.append([int(i)])
    return marks


def drawn(shape, xyz, r):
    """Voxels of the union of balls."""
    v = np.concatenate([np.column_stack(ball(shape, c, q * GROW)) for c, q in zip(xyz, r)])
    return tuple(np.unique(v, axis=0).T)


def rows_of(p):
    return list(csv.DictReader(open(p)))


def features(nn, p, touch):
    """nn: nnU-Net's score or nan (not marked); p: the judge's probabilities of every class but "none"; touch: score of
    the strongest nnU-Net mark that a new spot touches, or nan."""
    has, near = np.isfinite(nn), np.isfinite(touch)
    x = [np.ones(len(nn)), has.astype(float), np.where(has, logit(np.where(has, nn, 0.5)), 0)]
    x += [near.astype(float), np.where(near, logit(np.where(near, touch, 0.5)), 0)]
    for k in range(p.shape[1]):
        x += [np.where(has, logit(p[:, k]), 0), np.where(has, 0, logit(p[:, k]))]
    return np.column_stack(x)


def fit_all(x, y):
    """Logistic regression on standardised features. Very weak penalty (0.1 / n): correct new spots are rare (< 1 % of the
    rows), a usual penalty would push all of them to zero (seen in the test with a perfect judge)."""
    l2 = 0.1 / len(y)
    mu, sd = x[:, 1:].mean(0), x[:, 1:].std(0) + 1e-9
    z = np.column_stack([x[:, 0], (x[:, 1:] - mu) / sd])

    def f(w):
        s = z @ w
        p = 1 / (1 + np.exp(-s))
        return (np.logaddexp(0, s) - y * s).mean() + l2 * (w[1:] ** 2).sum(), z.T @ (p - y) / len(y) + 2 * l2 * np.r_[0, w[1:]]
    return {"mu": mu, "sd": sd, "w": minimize(f, np.zeros(z.shape[1]), jac=True, method="L-BFGS-B").x}


def use(m, q):
    """Common score of the rows q with a fitted regression."""
    return 1 / (1 + np.exp(-(np.column_stack([q[:, 0], (q[:, 1:] - m["mu"]) / m["sd"]]) @ m["w"])))


def fit(x, y):
    m = fit_all(x, y)
    return lambda q: use(m, q)


def right(v, ins, lab, data):
    """Would the scorer count these voxels as a hit? Returns (target id or 0, neutral)."""
    here, n = ins[v], len(v[0])
    target = here[lab[v] == 1]
    if len(target):
        k, c = np.unique(target[target > 0], return_counts=True)
        for i, m in sorted(zip(k, c), key=lambda q: -q[1]):
            if m / (n + (ins == i).sum() - m) >= 0.1:
                return int(i), False
    return 0, bool((lab[v] == 3).mean() + ((lab[v] == 2).mean() if data == "A" else 0) >= 0.5)


def read_case(job):
    """New marks of one case for one variant: the judge alone, and on places nnU-Net did not mark; with the judge's
    probabilities of their best spot and, for the fit, whether they are right."""
    case, a, variant = job
    z = np.load(os.path.join(a["spots"], case + ".npz"))
    run = a["runs"][variant][case]
    ps, s = np.load(os.path.join(run, "spots", case + ".npy")), z["spots"]
    if len(ps) != len(s):
        raise SystemExit("STOP: judge scores and spots differ in number")
    m = np.load(os.path.join(run, "marks_" + a["partner"], case + ".npz"))
    cmap = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(a["partner_dir"], case + "_candidates.nii.gz")))
    if tuple(z["full_shape"]) != cmap.shape:
        raise SystemExit("STOP: spots and partner marks are on different grids")
    if a["cases"]:                                                 # None = test check: the tumour maps stay closed
        lab, ins = (sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(a["cases"], case, n + ".nii.gz"))) for n in ("lesion_label", "lesion_instances"))
    xyz = s[:, :3] + z["offset"]

    def pack(use):
        g = [[use[i] for i in k] for k in group_spots(xyz[use], s[use, 3], ps[use, 1], TOP)] if len(use) else []
        ok = [right(drawn(cmap.shape, xyz[k], s[k, 3]), ins, lab, a["data"]) for k in g] if a["cases"] else [(0, True)] * len(g)
        return {"xyz": [xyz[k] for k in g], "r": [s[k, 3] for k in g], "p": ps[[k[0] for k in g]] if g else ps[:0], "right": ok,
                "touch": [np.nanmax(np.r_[touch[k], -1.0]) for k in g]}
    every, size, free = np.arange(len(s)), np.bincount(cmap.ravel()), []
    touch = np.full(len(s), np.nan)
    for i in every:
        v = ball(cmap.shape, xyz[i], s[i, 3] * GROW)
        k, c = np.unique(cmap[v], return_counts=True)
        k, c = k[k > 0], c[k > 0]
        if cmap[tuple(np.round(xyz[i]).astype(int))] or (c / (len(v[0]) + size[k] - c) >= 0.1).any():
            continue
        free.append(i)
        if len(k):
            touch[i] = max(a["pscore"].get((case, int(j)), 0.0) for j in k)
    free = np.array(free, int)
    return case, pack(every), pack(free), m["ids"], m["prob"]


def write_case(job):
    """One candidate map: the partner's marks (or none) + balls; returns the id of every ball that got a voxel."""
    case, ref, partner_map, balls, dst = job
    img = sitk.ReadImage(ref)
    shape = img.GetSize()[::-1]
    out = sitk.GetArrayFromImage(sitk.ReadImage(partner_map)).astype(np.uint16) if partner_map else np.zeros(shape, np.uint16)
    n, got = int(out.max()), []
    for c, r in balls:
        v = drawn(shape, c, r)
        free = out[v] == 0
        if free.sum() < 15:                                       # the scorer's smallest candidate
            got.append(0)
            continue
        n += 1
        out[tuple(x[free] for x in v)] = n
        got.append(n)
    o = sitk.GetImageFromArray(out)
    o.CopyInformation(img)
    part = dst[:-7] + ".part%d.nii.gz" % os.getpid()
    sitk.WriteImage(o, part, True)
    os.replace(part, dst)
    return got


def save(folder, cases, ref, partner_dir, balls, ball_scores, mark_scores, patient, workers):
    os.makedirs(folder, exist_ok=True)
    jobs = [(c, ref(c), os.path.join(partner_dir, c + "_candidates.nii.gz") if partner_dir else None, balls[c],
             os.path.join(folder, c + "_candidates.nii.gz")) for c in cases]
    with ProcessPoolExecutor(workers) as ex:
        got = list(ex.map(write_case, jobs, chunksize=4))
    with open(os.path.join(folder, "scores.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case_id", "candidate_id", "score"])
        for c, g in zip(cases, got):
            r = [(k, s) for k, s in mark_scores.get(c, [])] + [(k, s) for k, s in zip(g, ball_scores[c]) if k]
            w.writerows([[c, k, "%.6g" % s] for k, s in r] or [[c, 0, "0"]])
    with open(os.path.join(folder, "patient_scores.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case_id", "score"])
        w.writerows([[c, patient(c)] for c in cases])


def test_check(a):
    """joined_<variant> of the test cases with the frozen regression. Nothing here opens a tumour map: right / wrong is left
    to the scorer, and the partner's own maps give the grid."""
    m = json.load(open(a.frozen))
    v = m["variant"]
    if (m["data"], m["partner"]) != (a.data, a.partner) or a.variants != [v]:
        sys.exit("STOP: the frozen regression belongs to another view")
    m.update({k: np.array(m[k]) for k in ("mu", "sd", "w")})
    cases = [l.strip() for l in open(a.cases) if l.strip()]
    pscore = {(r["case_id"], int(r["candidate_id"])): float(r["score"]) for r in rows_of(os.path.join(a.partner_dir, "scores.csv"))}
    patient = {r["case_id"]: r["score"] for r in rows_of(os.path.join(a.partner_dir, "patient_scores.csv"))}
    args = {"spots": a.spots, "runs": {v: {c: a.judge_scores for c in cases}}, "partner": a.partner, "partner_dir": a.partner_dir,
            "data": a.data, "cases": None, "pscore": pscore}
    with ProcessPoolExecutor(a.workers) as ex:
        got = {r[0]: r[1:] for r in ex.map(read_case, [(c, args, v) for c in cases], chunksize=4)}
    F, _, where = table(cases, got, pscore, None)
    ms, bs = {}, {c: [] for c in cases}
    for (c, kind, k), p in zip(where, use(m, F)):
        if kind == "mark":
            ms.setdefault(c, []).append((k, p))
        else:
            bs[c].append(p)
    balls = {c: list(zip(got[c][1]["xyz"], got[c][1]["r"])) for c in cases}
    ref = lambda c: os.path.join(a.partner_dir, c + "_candidates.nii.gz")  # noqa: E731
    save(os.path.join(a.out, "joined_" + v), cases, ref, a.partner_dir, balls, bs, ms, lambda c: patient[c], a.workers)
    print("joined with the frozen regression: %d cases, %d marks, %d new spots; no tumour map opened" % (
        len(cases), sum(map(len, ms.values())), sum(map(len, bs.values()))))


def table(cases, got, pscore, status):
    """One row per mark of the partner and per new spot: features before scaling, right (1 / 0 / nan = left out), where.
    status None = test check: nothing is known about right or wrong."""
    X, Y, where = [], [], []
    for c in cases:
        _, free, num, pm = got[c]
        hit = {status[(c, int(k))][1] for k in num if status.get((c, int(k)), ("", ""))[0] == "TP"} if status else set()
        for k, p in zip(num, pm):
            st = status[(c, int(k))][0] if status else "neutral"
            X.append((pscore[(c, int(k))], np.nan, *p[1:])); where.append((c, "mark", int(k)))
            Y.append(np.nan if st == "neutral" else float(st == "TP"))
        for i in range(len(free["r"])):
            p = free["p"][i]
            X.append((np.nan, free["touch"][i] if free["touch"][i] >= 0 else np.nan, *p[1:])); where.append((c, "spot", i))
            tum, neutral = free["right"][i]
            Y.append(np.nan if neutral else float(tum > 0 and str(tum) not in hit))
    X = np.array(X, float)
    return features(X[:, 0], X[:, 2:], X[:, 1]), np.array(Y), where


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", required=True, choices=["A", "B"])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--spots", default=None)
    ap.add_argument("--models", default=None, help="default <project>/checkpoints/EXP-013")
    ap.add_argument("--partner", required=True)
    ap.add_argument("--partner-dir", required=True)
    ap.add_argument("--partner-score", default=None, help="the scorer's output folder of the partner alone, same cases")
    ap.add_argument("--cases", required=True)
    ap.add_argument("--release", default=None)
    ap.add_argument("--groups", default=None, help="B: case_id, group (patient)")
    ap.add_argument("--variants", nargs="+", default=["full", "noown"])
    ap.add_argument("--freeze", default=None, help="write one regression fitted on all --cases to this file and stop")
    ap.add_argument("--frozen", default=None, help="test check: apply this regression, tumour maps closed")
    ap.add_argument("--judge-scores", default=None, help="with --frozen: folder made by judge_test.py")
    ap.add_argument("--out", default=None)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if not a.frozen and not (a.partner_score and a.release) or not a.freeze and not a.out or a.frozen and not a.judge_scores:
        sys.exit("STOP: development needs --partner-score and --release, --frozen needs --judge-scores, all but --freeze need --out")
    if a.frozen:
        return test_check(a)
    cases = [l.strip() for l in open(a.cases) if l.strip()]
    models = a.models or os.path.join(a.project, "checkpoints", "EXP-013")
    runs = {}
    for v in a.variants:
        runs[v] = {}
        for d in glob.glob(os.path.join(models, "%s_%s*" % (a.data, v))):
            if not os.path.exists(os.path.join(d, "DONE")):
                sys.exit("STOP: %s is not finished" % os.path.basename(d))
            for f in glob.glob(os.path.join(d, "spots", "*.npy")):
                runs[v][os.path.basename(f)[:-4]] = d
        if set(cases) - set(runs[v]):
            sys.exit("STOP: %d cases have no judge score (%s)" % (len(set(cases) - set(runs[v])), v))
    # five groups for the cross-fitted common score
    if a.data == "A":
        group = {c: runs[a.variants[0]][c] for c in cases}        # the judge that scored the case = its held-out group
    else:
        pat = {r["case_id"]: r["group"] for r in rows_of(a.groups)}
        names = sorted({pat[c] for c in cases})
        k = np.random.default_rng(0).permutation(len(names)) % 5
        group = {c: int(k[names.index(pat[c])]) for c in cases}
    pscore = {(r["case_id"], int(r["candidate_id"])): float(r["score"]) for r in rows_of(os.path.join(a.partner_dir, "scores.csv"))}
    status = {(r["case_id"], int(r["candidate"])): (r["status"], r["lesion"]) for r in rows_of(os.path.join(a.partner_score, "candidates.csv"))}
    patient = {r["case_id"]: r["score"] for r in rows_of(os.path.join(a.partner_dir, "patient_scores.csv"))}
    ref = lambda c: os.path.join(a.release, "cases", c, "lesion_label.nii.gz")  # noqa: E731
    args = {"spots": os.path.join(a.spots or os.path.join(a.project, "work", "exp013"), a.data), "runs": runs, "partner": a.partner,
            "partner_dir": a.partner_dir, "data": a.data, "cases": os.path.join(a.release, "cases"), "pscore": pscore}
    report = {}
    for v in a.variants:
        with ProcessPoolExecutor(a.workers) as ex:
            got = {r[0]: r[1:] for r in ex.map(read_case, [(c, args, v) for c in cases], chunksize=4)}
        F, Y, where = table(cases, got, pscore, status)
        mark = np.array([w[1] == "mark" for w in where])
        if a.freeze:
            ok = np.isfinite(Y)
            m = fit_all(F[ok], Y[ok])
            json.dump({"data": a.data, "partner": a.partner, "variant": v, "cases": len(cases), "rows": int(ok.sum()), "right_marks": int(Y[ok & mark].sum()),
                       "right_new_spots": int(Y[ok & ~mark].sum()), **{k: x.tolist() for k, x in m.items()}}, open(a.freeze, "w"), indent=1)
            print("frozen: %s %s %s, %d cases, %d rows" % (a.data, a.partner, v, len(cases), ok.sum()))
            return
        G = np.array([str(group[w[0]]) for w in where])
        P, only = np.zeros(len(F)), np.zeros(len(F))
        for g in sorted(set(G)):
            tr = (G != g) & np.isfinite(Y)
            P[G == g] = fit(F[tr], Y[tr])(F[G == g])
            only[(G == g) & mark] = fit(F[tr & mark], Y[tr & mark])(F[(G == g) & mark])
        ms, rs, bs = {}, {}, {c: [] for c in cases}
        for (c, kind, k), p, o in zip(where, P, only):
            if kind == "mark":
                ms.setdefault(c, []).append((k, p)); rs.setdefault(c, []).append((k, o))
            else:
                bs[c].append(p)
        balls = {c: list(zip(got[c][1]["xyz"], got[c][1]["r"])) for c in cases}
        alone = {c: list(zip(got[c][0]["xyz"], got[c][0]["r"])) for c in cases}
        save(os.path.join(a.out, "joined_" + v), cases, ref, a.partner_dir, balls, bs, ms, lambda c: patient[c], a.workers)
        save(os.path.join(a.out, "rescored_" + v), cases, ref, a.partner_dir, {c: [] for c in cases}, {c: [] for c in cases}, rs, lambda c: patient[c], a.workers)
        save(os.path.join(a.out, "judge_" + v), cases, ref, None, alone, {c: got[c][0]["p"][:, 1] if len(got[c][0]["r"]) else [] for c in cases}, {},
             lambda c: "%.6f" % (max(got[c][0]["p"][:, 1]) if len(got[c][0]["r"]) else 0), a.workers)
        report[v] = {"cases": len(cases), "marks": int(mark.sum()), "new_spots": int((~mark).sum()),
                     "new_spots_on_a_missed_target": int(np.nansum(Y[~mark]))}
    json.dump(report, open(os.path.join(a.out, "join_%s.json" % a.data), "w"), indent=1)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
