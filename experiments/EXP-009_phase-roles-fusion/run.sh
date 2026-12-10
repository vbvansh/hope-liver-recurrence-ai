#!/bin/bash
# EXP-009 (no training, CPU): "phase roles" = the PVP-only model (EXP-005) finds the spots, the 4-phase model (EXP-001)
# judges them (evaluation/fuse.py: score = (1 - w) x spotter + w x judge; patient score from the judge). Control run:
# two 4-phase models in the same roles (spotter EXP-001, judge EXP-006), to see whether a gain comes from the phases'
# different jobs or just from having two models. For each run:
#   1. w in 0, 0.25, 0.5, 0.75, 1 on VALIDATION only; chosen w = best mean of FROC mean < 20 mm and AP (all lesions);
#      ties (within 0.001) -> the smaller w (rule fixed 9 Dec 2026, before the run);
#   2. validation + test fused with that w; pass marks chosen on validation (lesion best F1, patient best specificity
#      at >= 95 % sensitivity), both sets scored with them (bootstrap 1000); pictures;
# then paired tests EXP-001 / EXP-005 / EXP-009a / EXP-009b on validation and test (evaluation/compare.py).
# Run ids: EXP-009a (phase roles), EXP-009b (control). Outputs: outputs/experiments/EXP-009{a,b}/ (with case ids),
# small tables in this folder's results/ and experiments/comparisons/EXP-001_EXP-005_EXP-009a_EXP-009b/. ~1.5-2 h.
# Submit from the repo folder:  qsub experiments/EXP-009_phase-roles-fusion/run.sh
#$ -S /bin/bash
#$ -N hope_exp009
#$ -l tmem=8G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
# test overrides (defaults = the real run): EXP_ROOT (root holding outputs/experiments), CARD, COMPARE_DIR
E="${CARD:-experiments/EXP-009_phase-roles-fusion}"
R="${EXP_ROOT:-$HOPE_ROOT}"
X="$R/outputs/experiments"
CMP="${COMPARE_DIR:-experiments/comparisons/EXP-001_EXP-005_EXP-009a_EXP-009b}"
REL="$HOPE_ROOT/processed/v1"
echo "Job $JOB_ID started $(date)"
for x in EXP-001 EXP-005 EXP-006; do
    [ -f "$X/$x/EVAL_DONE" ] || { echo "STOP: $x has not been evaluated"; exit 1; }
done
mkdir -p "$E/results"

run_one() {   # run_one <RUN_ID> <spotter> <judge>
    local RUN="$1" SP="$2" JU="$3" O="$X/$1" w S
    mkdir -p "$O/sweep"
    cmp -s "$X/$SP/val_cases.txt" "$X/$JU/val_cases.txt" && cmp -s "$X/$SP/test_cases.txt" "$X/$JU/test_cases.txt" \
        || { echo "STOP: $SP and $JU were not scored on the same patients"; return 1; }
    cp "$X/$SP/val_cases.txt" "$X/$SP/test_cases.txt" "$O/"
    for w in 0 0.25 0.5 0.75 1; do
        "$HOPE_PYTHON" -I evaluation/fuse.py --spotter "$X/$SP/candidates_val" --judge "$X/$JU/candidates_val" \
            --cases "$O/val_cases.txt" --weight "$w" --out "$O/sweep/w$w/candidates" > /dev/null || return 1
        "$HOPE_PYTHON" -I -u evaluation/scorer.py --release "$REL" --cases "$O/val_cases.txt" \
            --pred "$O/sweep/w$w/candidates" --out "$O/sweep/w$w/score" --bootstrap 0 > /dev/null || return 1
    done
    W=$("$HOPE_PYTHON" -I - "$O/sweep" "$E/results/${RUN}_weight_choice.md" "$RUN" "$SP" "$JU" <<'EOF'
import csv, sys
d, out, run, sp, ju = sys.argv[1:]
rows = []
for w in ("0", "0.25", "0.5", "0.75", "1"):
    m = next(csv.DictReader(open("%s/w%s/score/metrics.csv" % (d, w))))
    num = lambda k: float(m[k]) if m[k] not in ("", "nan", "None") else float("nan")
    f, ap = num("val_froc_mean_lt20"), num("val_ap_all")
    ok = [v for v in (f, ap) if v == v]
    rows.append((w, f, ap, sum(ok) / len(ok) if ok else float("-inf"), num("val_froc_mean_all"), num("val_patient_auroc")))
best = max(r[3] for r in rows)
chosen = next(r[0] for r in rows if r[3] >= best - 0.001)   # ties -> the smaller weight
lines = ["# %s: choice of the judge's weight w (validation only)" % run, "",
         "Spotter %s, judge %s; score = (1 - w) x spotter + w x judge; patient score from the judge. "
         "Rule (fixed before the run): best mean of FROC mean < 20 mm and AP; ties within 0.001 -> smaller w." % (sp, ju), "",
         "| w | FROC mean < 20 mm | AP all | Mean (rule) | FROC mean all | Patient AUROC |", "|---|---|---|---|---|---|"]
lines += ["| %s%s | %.3f | %.3f | %.3f | %.3f | %.3f |" % (r[0], " (chosen)" if r[0] == chosen else "", *r[1:]) for r in rows]
open(out, "w").write("\n".join(lines) + "\n")
print(chosen)
EOF
)
    [ -n "$W" ] || { echo "WEIGHT CHOICE FAILED ($RUN)"; return 1; }
    echo "$RUN: spotter $SP, judge $JU, weight chosen on validation: $W"
    for S in val test; do
        "$HOPE_PYTHON" -I evaluation/fuse.py --spotter "$X/$SP/candidates_$S" --judge "$X/$JU/candidates_$S" \
            --cases "$O/${S}_cases.txt" --weight "$W" --out "$O/candidates_$S" || return 1
    done
    "$HOPE_PYTHON" -I -u evaluation/scorer.py --release "$REL" --cases "$O/val_cases.txt" --pred "$O/candidates_val" \
        --out "$O/choose_on_val" --bootstrap 0 > /dev/null || return 1
    read -r THR PTHR <<< "$("$HOPE_PYTHON" -I - "$O/choose_on_val/settings.json" "$O/pass_marks.json" "$W" "$SP" "$JU" <<'EOF'
import json, sys
s = json.load(open(sys.argv[1]))
t, p = s["best_f1_threshold"], s["patient_threshold_for_min_sensitivity"]
note = []
if t != t:
    t = 0.5; note.append("no best-F1 threshold on validation: lesion pass mark 0.5")
if p != p:
    p = 0.5; note.append("patient threshold undefined on validation: 0.5")
json.dump({"lesion_threshold": t, "lesion_rule": "best F1 on validation", "patient_threshold": p,
           "patient_rule": "best specificity while flagging >= 95 % of cancer patients, on validation",
           "judge_weight": float(sys.argv[3]), "spotter": sys.argv[4], "judge": sys.argv[5],
           "scorer_version": s["scorer_version"], "notes": note}, open(sys.argv[2], "w"), indent=1)
print(repr(t), repr(p))
EOF
)"
    [ -n "$PTHR" ] || { echo "PASS MARK CHOICE FAILED ($RUN)"; return 1; }
    echo "$RUN: pass marks chosen on validation: lesion $THR, patient $PTHR"
    for S in val test; do
        "$HOPE_PYTHON" -I -u evaluation/scorer.py --release "$REL" --cases "$O/${S}_cases.txt" --pred "$O/candidates_$S" \
            --out "$O/score_$S" --bootstrap 1000 --threshold "$THR" --patient-threshold "$PTHR" > /dev/null || return 1
        echo "$RUN $S: $(sed -n 2p "$O/score_$S/metrics.csv")"
        for f in summary.md froc.csv settings.json; do cp "$O/score_$S/$f" "$E/results/${RUN}_${S}_$f"; done
        sed "1s/val_/${S}_/g" "$O/score_$S/metrics.csv" > "$E/results/${RUN}_${S}_metrics.csv"
        "$HOPE_PYTHON" -I -u evaluation/pictures.py --release "$REL" --pred "$O/candidates_$S" --score "$O/score_$S" \
            --out "$O/pictures/$S" > /dev/null || return 1
    done
    cp "$O/pass_marks.json" "$E/results/${RUN}_pass_marks.json"
    touch "$O/EVAL_DONE"
}

run_one EXP-009a EXP-005 EXP-001 || { echo "EXP-009a FAILED"; exit 1; }
run_one EXP-009b EXP-001 EXP-006 || { echo "EXP-009b FAILED"; exit 1; }
C="$X/compare/EXP-001_EXP-005_EXP-009a_EXP-009b"
"$HOPE_PYTHON" -I -u evaluation/compare.py --root "$R" --release "$REL" --exps EXP-001 EXP-005 EXP-009a EXP-009b --splits val test \
    --out "$C" --bootstrap 2000 > /dev/null || { echo "COMPARE FAILED"; exit 1; }
mkdir -p "$CMP"
cp "$C/summary.md" "$C/compare.csv" "$C/mcnemar.csv" "$CMP/"
grep -c "" "$CMP/compare.csv"
echo "Job finished $(date), exit status 0"
