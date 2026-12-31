#!/bin/bash
# EXP-016, step 3: the new model (new_model.py, network.py) on one GPU. First cache.sh (CPU).
#   smoke     GPU, about 15 min: practice, training, continuing after a stop, prediction and scoring on a few pairs; prints the speed.
#             The later steps refuse to start without it (NEW_MODEL_SMOKE_DONE).
#   practice  the encoder learns from single scans of the training patients, no labels
#   train     array: 1 = the method (map + practice)   ablations: 2 = without the map   3 = without the practice
#             4 = map from the last scan only (no older places)   5 = without looking around (same place only)   6 = without the last scan
#             each followed by the prediction of all validation and test pairs. SEED=1, 2, ... for repeated trainings.
# Submit from the repo folder:
#   qsub -N hope_new_smoke    -hold_jid hope_new_cache    experiments/EXP-016_searcher/run.sh smoke
#   qsub -N hope_new_practice -hold_jid hope_new_smoke    experiments/EXP-016_searcher/run.sh practice
#   qsub -N hope_new_train    -hold_jid hope_new_practice -t 1-3 experiments/EXP-016_searcher/run.sh train
# Output: checkpoints/<run>/, outputs/experiments/<run>/cand_{val,test}/; runs EXP-016-practice, EXP-016-new, -new-nomap, -new-nopractice, -new-nogone, -new-nolook, -new-nolast
#$ -S /bin/bash
#$ -N hope_new
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100
#$ -l tmem=48G
#$ -l h_rt=48:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
H=experiments/EXP-016_searcher; C="$HOPE_ROOT/checkpoints"; E="$HOPE_ROOT/outputs/experiments"; W="$HOPE_ROOT/work/exp016_smoke"
PY=("$HOPE_ROOT/envs/totalseg/bin/python" -I -u $H/new_model.py); P=(--project "$HOPE_ROOT")
echo "Job ${JOB_ID:-local} task ${SGE_TASK_ID:-none} started $(date): $1"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
fail() { echo "$1 FAILED"; echo "Job finished $(date), exit status 1"; exit 1; }
case "${1:?smoke, practice or train}" in
    smoke)
        T="$W/${JOB_ID:-local}"; mkdir -p "$T"
        "${PY[@]}" practice "${P[@]}" --out "$T/practice" --steps 200 --every 100 --limit 64 || fail PRACTICE
        "${PY[@]}" train "${P[@]}" --out "$T/run" --start "$T/practice" --steps 200 --every 100 --check 60 --limit 60 || fail TRAINING
        rm "$T/run/DONE"
        "${PY[@]}" train "${P[@]}" --out "$T/run" --start "$T/practice" --steps 300 --every 100 --check 60 --limit 60 || fail CONTINUING
        nvidia-smi --query-gpu=memory.used --format=csv,noheader
        "${PY[@]}" predict "${P[@]}" --out "$T/run" --split val --limit 6 --to "$T/cand/smoke/cand_val" || fail PREDICTION
        if [ -f "$E/round2/release/lesions.csv" ]; then
        "$HOPE_PYTHON" -I -c "import csv,sys; print('\n'.join(r['case_id'] for r in csv.DictReader(open(sys.argv[1]))))" "$T/cand/smoke/cand_val/patient_scores.csv" > "$T/cases.txt"
        "$HOPE_PYTHON" -I evaluation/scorer.py --release "$E/round2/release" --cases "$T/cases.txt" --pred "$T/cand/smoke/cand_val" --out "$T/score" --positive 1 \
            --background-classes 2 --bootstrap 0 > /dev/null || fail SCORING
        else echo "scoring skipped: prepare.sh has not made the release yet"; fi
        touch "$C/NEW_MODEL_SMOKE_DONE"; echo "SMOKE TEST PASSED";;
    practice)
        [ -f "$C/NEW_MODEL_SMOKE_DONE" ] || fail "the smoke test has not passed: START"
        "${PY[@]}" practice "${P[@]}" --out "$C/EXP-016-practice" --steps "${STEPS:-40000}" --batch 8 || fail PRACTICE;;
    train)
        [ -f "$C/EXP-016-practice/DONE" ] || [ "$SGE_TASK_ID" = 3 ] || fail "the practice has not finished: START"
        [ -f "$C/NEW_MODEL_SMOKE_DONE" ] || fail "the smoke test has not passed: START"
        R=EXP-016-new; X=(--start "$C/EXP-016-practice")
        case "$SGE_TASK_ID" in 1) ;; 2) R=$R-nomap; X+=(--no-map);; 3) R=$R-nopractice; X=();;
            4) R=$R-nogone; X+=(--no-gone);; 5) R=$R-nolook; X+=(--no-look);; 6) R=$R-nolast; X+=(--no-last);; *) fail "unknown task: START";; esac
        S="${SEED:-0}"; [ "$S" = 0 ] || R="$R-s$S"
        "${PY[@]}" train "${P[@]}" --out "$C/$R" --seed "$S" --steps "${STEPS:-60000}" "${X[@]}" || fail TRAINING
        for s in val test; do "${PY[@]}" predict "${P[@]}" --out "$C/$R" --split $s --to "$E/$R/cand_$s" || fail "PREDICTION ($s)"; done;;   # settings.json knows the switches
    *) fail "unknown step $1: START";;
esac
echo "Job finished $(date), exit status 0"
