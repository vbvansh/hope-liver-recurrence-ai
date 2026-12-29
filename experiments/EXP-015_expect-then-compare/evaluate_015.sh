#!/bin/bash
# EXP-015, step 3: join every judge with model B (EXP-013's join.py), score with the shared scorer, compare, one page.
# Views (validation only): main = 138 pairs, partner model B (the rule); clean = these + the 60 clean pairs (shown next to it).
# Methods: nnunet (model B alone), e1-e3 (expect, seeds 1-3), c1-c3 (compare), old (EXP-013's judge = today's best method).
# Output: outputs/experiments/EXP-015/<view>/ + summary.md; the page is copied to the card's results/. CPU, ~30-60 min.
#   qsub -hold_jid hope_e15_judge experiments/EXP-015_expect-then-compare/evaluate_015.sh
# Environment for tests: VIEWS, METHODS, W, BOOT, CARD, CASES (list), MODELS.
#$ -S /bin/bash
#$ -N hope_e15_eval
#$ -pe smp 7
#$ -l tmem=4G
#$ -l h_rt=10:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
HERE=experiments/EXP-015_expect-then-compare; OLD=experiments/EXP-013_own-liver-comparison; PY=("$HOPE_PYTHON" -I -u); E="$HOPE_ROOT/outputs/experiments"
W="${W:-$E/EXP-015}"; BOOT="${BOOT:-2000}"; CARD="${CARD:-$HERE/results}"; MODELS="${MODELS:-$HOPE_ROOT/checkpoints/EXP-015}"; METHODS="${METHODS:-e1 e2 e3 c1 c2 c3 old}"
echo "Job ${JOB_ID:-local} started $(date)"
score() {   # <view folder> <method> <candidates> <release> <pass-mark list> <case list>
    local O="$1/outputs/experiments/$2" T; mkdir -p "$O"; ln -sfn "$3" "$O/candidates_dev"; cp "$6" "$O/dev_cases.txt"
    "${PY[@]}" evaluation/scorer.py --release "$4" --cases "$5" --pred "$3" --out "$O/choose" --positive 1 --background-classes 2 --bootstrap 0 > /dev/null || return 1
    T=$("$HOPE_PYTHON" -I -c "
import json,sys; s=json.load(open(sys.argv[1])); t=s['best_f1_threshold']; t=0.5 if t!=t else t
json.dump({'lesion_threshold':t,'patient_threshold':0.5,'rule':'best F1 on the validation pass-mark list'},open(sys.argv[2],'w')); print(repr(t))" "$O/choose/settings.json" "$O/pass_marks.json") || return 1
    "${PY[@]}" evaluation/scorer.py --release "$4" --cases "$6" --pred "$3" --out "$O/score_dev" --positive 1 --background-classes 2 --bootstrap 0 --threshold "$T" > /dev/null
}
for V in ${VIEWS:-main clean}; do
    D="$W/$V"; mkdir -p "$D"
    if [ $V = main ]; then P=EXP-011b-B; PD="$E/EXP-011b/eval/views/candidates/EXP-011b-B/new_val"; REL="$E/EXP-011b/pair_release"; C="$REL/lists/val.txt"
    else P=EXP-011b-B-all; PD="$E/EXP-012/eval/views/candidates/EXP-011b-B/new_valall"; REL="$E/EXP-012/val_all"; C="$D/all_val.txt"; tail -n +2 "$REL/manifest.csv" | cut -d, -f1 | sort > "$C"; fi
    PM="$REL/lists/val_passmark.txt"; [ -n "${CASES:-}" ] && { C="$CASES"; PM="$CASES"; }
    score "$D" nnunet "$PD" "$REL" "$PM" "$C" || { echo "SCORER FAILED (nnunet)"; exit 1; }
    pids=""; n=0
    for m in $METHODS; do
        case $m in e?) R="$MODELS"; N="expect_s${m#e}";; c?) R="$MODELS"; N="compare_s${m#c}";; old) R="$HOPE_ROOT/checkpoints/EXP-013"; N=noown;; esac
        ( "${PY[@]}" $OLD/join.py --project "$HOPE_ROOT" --data B --models "$R" --variants $N --partner $P --partner-dir "$PD" --partner-score "$D/outputs/experiments/nnunet/score_dev" \
              --cases "$C" --release "$REL" --groups "$REL/lists/groups.csv" --out "$D/cand_$m" --workers 2 > /dev/null || exit 1
          score "$D" $m "$D/cand_$m/joined_$N" "$REL" "$PM" "$C" ) & pids="$pids $!"; n=$((n + 1))
        [ $((n % 3)) = 0 ] && { for p in $pids; do wait "$p" || { echo "JOINING OR SCORING FAILED ($V)"; exit 1; }; done; pids=""; }
    done
    for p in $pids; do wait "$p" || { echo "JOINING OR SCORING FAILED ($V)"; exit 1; }; done
    echo "$V scored $(date)"
done
"${PY[@]}" $HERE/summarise_015.py --root "$W" --experiments "$E" --views ${VIEWS:-main clean} --methods $METHODS --alone "$MODELS/alone" --spots "$HOPE_ROOT/work/exp013/B" --groups "$E/EXP-012/val_all/lists/groups.csv" \
    --bootstrap "$BOOT" --out "$W/summary.md" || { echo "SUMMARY FAILED"; exit 1; }
mkdir -p "$CARD" && cp "$W/summary.md" "$CARD/EXP-015_summary.md"
touch "$W/EVAL_DONE"; echo "Job finished $(date), exit status 0"
