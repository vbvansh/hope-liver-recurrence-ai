#!/bin/bash
# EXP-011b: score model A (later scan only) and model B (later + aligned earlier scan) and compare them (plan note
# docs/notes/2026-12-16_exp011b_plan.md; every number from evaluation/scorer.py).
#   1. candidates per model from the saved probabilities: "new" = the new-tumour probability (class 1); "all" = new +
#      already there (classes 1 + 2), only for the all-tumours view;
#   2. pass marks per model on VALIDATION only, on lists/val_passmark.txt (at most 3 pairs per patient): lesion = best F1
#      in the strict view; pair = best specificity while flagging >= 95 % of the pairs with a new tumour (pairs with only
#      unsure tumours left out). The all-tumours view has its own lesion pass mark (best F1, same pairs);
#   3. three views: strict (headline: a detection on an already-there tumour is a false alarm), lenient (neutral), all
#      (new + already there are targets); splits val, test, testv1 (HCC), testv2 (other cancers), valpair / testpair
#      (pair level: without unsure-only pairs); strict only: the test-only types appears / gone / clean (+ _pvpv = both
#      portal-venous) and extrapair (all three together, pair level) when their predictions exist (predict_extra.sh);
#   4. A vs B: paired bootstrap over PATIENTS (compare.py --groups) + exact McNemar; summarise_011b.py makes the
#      readable tables. The probability files are deleted at the end (KEEP_NPZ=1 keeps them).
# Output: outputs/experiments/EXP-011b/eval/ ; small tables (counts only) in the card's results/EXP-011b_*.
# Usage (from the repo folder):  qsub [-hold_jid ...] experiments/EXP-011_longitudinal-new-tumours/evaluate_011b.sh
# Another pair of models (EXP-012, 25 Dec 2026: B vs B trained with clean scans added): RUN_A / RUN_B + ID_A / ID_B,
#   LET_A / LET_B (names in the tables), PREFIX (names of the card's tables), CAND_A (finished candidates of RUN_A from
#   an earlier evaluation, so its probability files are not needed), and VREL + VCAND=pred_extraval: a second pass mark
#   chosen on validation pairs that include clean scans, shown as an extra strict table (view strict2).
# Environment for tests: ROOT, BASE, REL, XREL, OUTDIR, RUN_A / RUN_B, ID_A / ID_B, TR, BOOT, CARD.
#$ -S /bin/bash
#$ -N hope_eval011b
#$ -pe smp 6
#$ -l tmem=4G
#$ -l h_rt=12:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
HERE=experiments/EXP-011_longitudinal-new-tumours
ROOT="${ROOT:-$HOPE_ROOT}"; PL=nnUNetResEncUNetMPlans; TR="${TR:-nnUNetTrainer}"; BOOT="${BOOT:-2000}"
REL="${REL:-$HOPE_ROOT/outputs/experiments/EXP-011b/pair_release}"
XREL="${XREL:-$HOPE_ROOT/outputs/experiments/EXP-011b/extra_release}"
W="${OUTDIR:-$ROOT/outputs/experiments/EXP-011b/eval}"; CARD="${CARD-$HERE/results}"
RUN_A="${RUN_A:-EXP-011b-A}"; RUN_B="${RUN_B:-EXP-011b-B}"; ID_A="${ID_A:-511}"; ID_B="${ID_B:-512}"
LET_A="${LET_A:-A}"; LET_B="${LET_B:-B}"; PREFIX="${PREFIX:-EXP-011b}"; CAND_A="${CAND_A:-}"; VREL="${VREL:-}"
TITLE="${TITLE:-EXP-011b: model A (later scan only) vs model B (later scan + aligned earlier scan)}"
PY=("$HOPE_PYTHON" -I -u)
echo "Job $JOB_ID started $(date): $PREFIX evaluation, $RUN_A vs $RUN_B"
fold() { ls -d "$ROOT/checkpoints/$1/nnUNet_results/Dataset$2_"*"/${TR}__${PL}__3d_fullres/fold_0" 2>/dev/null | head -1; }
EXTRA=1
for r in "$RUN_A:$ID_A" "$RUN_B:$ID_B"; do
    run=${r%%:*}; F=$(fold "$run" "${r##*:}")
    [ -f "$F/TRAIN_DONE" ] && [ -f "$ROOT/outputs/experiments/$run/pred_test/PREDICT_DONE" ] \
        || { echo "STOP: training or test prediction of $run has not finished"; exit 1; }
    [ -f "$ROOT/outputs/experiments/$run/pred_extra/PREDICT_DONE" ] || EXTRA=0
    [ -z "$VREL" ] || [ -f "$ROOT/outputs/experiments/$run/pred_extraval/PREDICT_DONE" ] \
        || { echo "STOP: predictions of $run on the clean validation pairs are missing"; exit 1; }
done
[ "$EXTRA" = 1 ] && echo "extra test types: yes" || echo "extra test types: predictions missing, main set only"
mkdir -p "$W/lists"
grep -Fxf "$REL/lists/val_pairlevel.txt" "$REL/lists/val_passmark.txt" > "$W/lists/passmark_pairlevel.txt"
grep '^V1-' "$REL/lists/test.txt" > "$W/lists/testv1.txt"; grep '^V2B' "$REL/lists/test.txt" > "$W/lists/testv2.txt"

score() {   # <view> <run> <split> <release> <case list> <candidates> <positive> <background> <thr> <pair thr>
    local D="$W/$1/outputs/experiments/$2"; mkdir -p "$D"
    cp "$5" "$D/$3_cases.txt"; ln -sfn "$6" "$D/candidates_$3"
    [ -s "$5" ] || return 0
    "${PY[@]}" evaluation/scorer.py --release "$4" --cases "$5" --pred "$6" --out "$D/score_$3" --positive "$7" \
        --background-classes "$8" --bootstrap 0 --threshold "$9" --patient-threshold "${10}" > /dev/null \
        || { echo "SCORER FAILED ($1 $2 $3)"; return 1; }
}
pick() { "$HOPE_PYTHON" -I -c "
import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]; print(repr(0.5 if v!=v else v))" "$1" "$2"; }

one_view() {   # <view> <run> <new-tumour mark> <pair mark> <all-tumours mark> <candidates>
    local view=$1 run=$2 T=$3 P=$4 TA=$5 C=$6 L="$REL/lists" X="$XREL/lists" s
    local D="$W/$view/outputs/experiments/$run" pos=1 bg="" t=$T kind=new; mkdir -p "$D"
    case "$view" in strict*) bg=2;; esac; [ "$view" = all ] && { pos=1,2; t=$TA; kind=all; }
    "$HOPE_PYTHON" -I -c "
import json,sys; json.dump({'lesion_threshold': float(sys.argv[1]), 'patient_threshold': float(sys.argv[2]),
    'rule': 'validation (val_passmark): lesion best F1, pair best specificity at >= 95 % sensitivity'}, open(sys.argv[3],'w'), indent=1)" "$t" "$P" "$D/pass_marks.json"
    for s in val:val valpair:val_pairlevel test:test testpair:test_pairlevel; do
        score $view "$run" "${s%%:*}" "$REL" "$L/${s##*:}.txt" "$C/${kind}_$(echo "${s%%:*}" | sed 's/pair//')" $pos "$bg" "$t" "$P" || return 1
    done
    for s in testv1 testv2; do
        score $view "$run" $s "$REL" "$W/lists/$s.txt" "$C/${kind}_test" $pos "$bg" "$t" "$P" || return 1
    done
    if [ -n "$bg" ] && [ "$EXTRA" = 1 ]; then
        for s in appears gone clean appears_pvpv gone_pvpv clean_pvpv extrapair:all_pairlevel; do
            score $view "$run" "${s%%:*}" "$XREL" "$X/${s##*:}.txt" "$C/new_extra" 1 2 "$t" "$P" || return 1
        done
    fi
}
one_model() {   # <run> <dataset id> [folder with this run's finished candidates]
    local run=$1 F O C s c view; F=$(fold "$1" "$2"); O="$ROOT/outputs/experiments/$run"; C="$W/candidates/$run"
    if [ -n "$3" ] && [ ! -d "$C" ]; then
        for s in new_val new_test all_val all_test $([ "$EXTRA" = 1 ] && echo new_extra); do
            [ -s "$3/$s/scores.csv" ] && [ -s "$3/$s/patient_scores.csv" ] || { echo "STOP: finished candidates $s of $run missing"; return 1; }
        done
        mkdir -p "$W/candidates" && cp -r "$3" "$C.part" && mv "$C.part" "$C" || return 1
        echo "$run: finished candidates reused"
    fi
    for s in val test extra; do
        [ "$s" = extra ] && [ "$EXTRA" = 0 ] && continue
        local npz="$O/pred_$s" rel="$REL"; [ "$s" = val ] && npz="$F/validation"; [ "$s" = extra ] && rel="$XREL"
        "${PY[@]}" evaluation/candidates_from_nnunet.py --npz-dir "$npz" --release "$rel" --out "$C/new_$s" --classes 1 \
            --patient-classes 1 > /dev/null || { echo "CANDIDATES FAILED ($run new $s)"; return 1; }
        [ "$s" = extra ] && continue
        "${PY[@]}" evaluation/candidates_from_nnunet.py --npz-dir "$npz" --release "$rel" --out "$C/all_$s" --classes 1,2 \
            --patient-classes 1,2 > /dev/null || { echo "CANDIDATES FAILED ($run all $s)"; return 1; }
    done
    local L="$REL/lists"
    score ../choose/strict "$run" pm "$REL" "$L/val_passmark.txt" "$C/new_val" 1 2 0.5 0.5 || return 1
    score ../choose/pair "$run" pm "$REL" "$W/lists/passmark_pairlevel.txt" "$C/new_val" 1 2 0.5 0.5 || return 1
    score ../choose/all "$run" pm "$REL" "$L/val_passmark.txt" "$C/all_val" 1,2 "" 0.5 0.5 || return 1
    local J="outputs/experiments/$run/score_pm/settings.json" T P TA
    T=$(pick "$W/../choose/strict/$J" best_f1_threshold); P=$(pick "$W/../choose/pair/$J" patient_threshold_for_min_sensitivity)
    TA=$(pick "$W/../choose/all/$J" best_f1_threshold)
    [ -n "$T" ] && [ -n "$P" ] && [ -n "$TA" ] || { echo "PASS MARK CHOICE FAILED ($run)"; return 1; }
    echo "$run pass marks (validation): new tumour $T, pair $P, all tumours $TA"
    local pids="" v ok=0
    if [ -n "$VREL" ]; then   # second pass marks: validation pairs incl. those with a clean scan
        local T2 P2
        "${PY[@]}" evaluation/candidates_from_nnunet.py --npz-dir "$O/pred_extraval" --release "$VREL" --out "$C/new_extraval" \
            --classes 1 --patient-classes 1 > /dev/null || { echo "CANDIDATES FAILED ($run new extraval)"; return 1; }
        "${PY[@]}" "$HERE/merge_candidates.py" --sets "$C/new_val" "$C/new_extraval" --out "$C/new_valall" || return 1
        score ../choose/strict2 "$run" pm "$VREL" "$VREL/lists/val_passmark.txt" "$C/new_valall" 1 2 0.5 0.5 || return 1
        score ../choose/pair2 "$run" pm "$VREL" "$VREL/lists/val_passmark_pairlevel.txt" "$C/new_valall" 1 2 0.5 0.5 || return 1
        T2=$(pick "$W/../choose/strict2/$J" best_f1_threshold); P2=$(pick "$W/../choose/pair2/$J" patient_threshold_for_min_sensitivity)
        [ -n "$T2" ] && [ -n "$P2" ] || { echo "SECOND PASS MARK CHOICE FAILED ($run)"; return 1; }
        echo "$run second pass marks (validation incl. clean scans): new tumour $T2, pair $P2"
        one_view strict2 "$run" "$T2" "$P2" "$TA" "$C" & pids="$pids $!"
    fi
    for v in strict lenient all; do one_view "$v" "$run" "$T" "$P" "$TA" "$C" & pids="$pids $!"; done   # side by side
    for v in $pids; do wait "$v" || ok=1; done
    return $ok
}
W0="$W"; W="$W/views"; mkdir -p "$W"; cp -r "$W0/lists" "$W/"
one_model "$RUN_A" "$ID_A" "$CAND_A" & pa=$!
one_model "$RUN_B" "$ID_B" "" & pb=$!
wait $pa || exit 1; wait $pb || exit 1
echo "scoring done $(date)"
SPL=(val test testpair); for s in testv1 testv2; do [ -s "$W/lists/$s.txt" ] && SPL+=($s); done
for view in strict lenient all; do
    "${PY[@]}" evaluation/compare.py --root "$W/$view" --exps "$RUN_A" "$RUN_B" --splits "${SPL[@]}" \
        --release "$REL" --groups "$REL/lists/groups.csv" --bootstrap "$BOOT" --out "$W0/compare/$view" > /dev/null \
        || { echo "COMPARE FAILED ($view)"; exit 1; }
done
if [ "$EXTRA" = 1 ]; then
    "${PY[@]}" evaluation/compare.py --root "$W/strict" --exps "$RUN_A" "$RUN_B" --splits appears extrapair --release "$XREL" \
        --groups "$XREL/lists/groups.csv" --bootstrap "$BOOT" --out "$W0/compare/extra" > /dev/null || { echo "COMPARE FAILED (extra)"; exit 1; }
fi
"${PY[@]}" "$HERE/summarise_011b.py" --views "$W" --runs "$RUN_A" "$RUN_B" --groups "$REL/lists/groups.csv" "$XREL/lists/groups.csv" \
    --title "$TITLE" --letters "$LET_A" "$LET_B" --out "$W0/summary" --bootstrap "$BOOT" || { echo "SUMMARY FAILED"; exit 1; }
if [ -n "$CARD" ]; then
    mkdir -p "$CARD"
    cp "$W0/summary/summary.md" "$CARD/${PREFIX}_summary.md"; cp "$W0/summary/results.csv" "$CARD/${PREFIX}_results.csv"
    for c in "$W0"/compare/*/; do n=$(basename "$c"); cp "$c/summary.md" "$CARD/${PREFIX}_compare_$n.md"; done
fi
if [ "${KEEP_NPZ:-0}" != 1 ]; then
    for r in "$RUN_A:$ID_A" "$RUN_B:$ID_B"; do
        run=${r%%:*}; F=$(fold "$run" "${r##*:}")
        rm -f "${F:?}"/validation/*.npz "$ROOT/outputs/experiments/${run:?}"/pred_test/*.npz
        [ "$EXTRA" = 1 ] && rm -f "$ROOT/outputs/experiments/${run:?}"/pred_extra/*.npz
        [ -n "$VREL" ] && rm -f "$ROOT/outputs/experiments/${run:?}"/pred_extraval/*.npz
    done
    echo "probability files removed (candidates and scores kept)"
fi
touch "$W0/EVAL_DONE"
echo "Job finished $(date), exit status 0"
