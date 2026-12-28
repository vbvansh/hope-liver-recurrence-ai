#!/bin/bash
# EXP-013 test check, step 4: test pictures (kept for every experiment, rule of 25 Dec 2026; only to look, never to tune).
#   paperA_all/          every found and missed tumour and every false alarm of the joined method (170 patients)
#   paperA_never_marked/ the small tumours nnU-Net never marks: now found / still missed, and the new false alarms
#   paperB_{test,appears,gone,clean}/  model B alone next to model B + judge, one picture per new tumour and false alarm
# Output: outputs/experiments/EXP-013/pictures/test/ (case ids only in index.csv: keep on disk). CPU, ~15-30 min.
#   qsub -hold_jid hope_e13_teval experiments/EXP-013_own-liver-comparison/pictures_test.sh
# Environment for tests: W, OUT, TEST, LIMIT, SPLITS, RX, IX.
#$ -S /bin/bash
#$ -N hope_e13_tpics
#$ -pe smp 4
#$ -l tmem=4G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
HERE=experiments/EXP-013_own-liver-comparison; E="$HOPE_ROOT/outputs/experiments"; N="$HOPE_ROOT/processed/nnunet"; PY=("$HOPE_PYTHON" -I -u)
W="${W:-$E/EXP-013/test}"; OUT="${OUT:-$E/EXP-013/pictures/test}"; TEST="${TEST:-test}"; LIMIT="${LIMIT:-0}"
RX="${RX:-$E/EXP-011b/extra_release}"; IX="${IX:-$N/exp011b_extra/B}"; A="$W/A_007b/outputs/experiments/joined_noown"
echo "Job ${JOB_ID:-local} started $(date)"
[ -f "$W/EVAL_DONE" ] || { echo "STOP: the test check has not been scored yet"; exit 1; }
"${PY[@]}" evaluation/pictures.py --release "$HOPE_ROOT/processed/v1" --pred "$A/candidates_$TEST" --score "$A/score_$TEST" --out "$OUT/paperA_all" --limit "$LIMIT" \
    || { echo "PICTURES FAILED (A)"; exit 1; }
"${PY[@]}" $HERE/new_finds.py --view "$W/A_007b" --release "$HOPE_ROOT/processed/v1" --out "$OUT/paperA_never_marked" --method joined_noown --split "$TEST" \
    || { echo "PICTURES FAILED (A, never marked)"; exit 1; }
for s in ${SPLITS:-$TEST appears gone clean}; do
    R="$RX"; I="$IX"
    [ "$s" = "$TEST" ] && { R="$E/EXP-011b/pair_release"; I="$N/nnUNet_raw/Dataset512_EXP011B_WithPrior/images$([ "$TEST" = test ] && echo Ts || echo Tr)"; }
    "${PY[@]}" experiments/EXP-011_longitudinal-new-tumours/pair_pictures.py --view "$W/B/strict" --split "$s" --runs nnunet joined_noown --names "model B alone" "model B with judge" \
        --release "$R" --images "$I" --aligned "$E/EXP-011a/aligned" --pairs "$E/EXP-011a/pairs/pairs.csv" --out "$OUT/paperB_$s" --workers "${NSLOTS:-2}" --limit "$LIMIT" \
        || { echo "PICTURES FAILED (B $s)"; exit 1; }
done
echo "TEST PICTURES DONE: $(find "$OUT" -name '*.png' | wc -l) pictures"
echo "Job finished $(date), exit status 0"
