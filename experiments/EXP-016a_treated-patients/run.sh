#!/bin/bash
# EXP-016a, step 2 (GPU): training and prediction (train016a.py). First cohort.sh.
#   smoke  about 15 min: the three ways with a few steps, continuing after a stop, prediction and scoring of a few pairs; the trainings refuse to start without it
#   train  array: 1 = way A (all patients)   2 = way B (only treated patients)   3 = way C (first all, then treated patients)
#                 4 = EXP-016 as it is, prediction of the same patients (the method to beat)
# Submit from the repo folder:
#   qsub -N hope_16a_smoke -hold_jid hope_coh_build        experiments/EXP-016a_treated-patients/run.sh smoke
#   qsub -N hope_16a       -hold_jid hope_16a_smoke -t 1-4 experiments/EXP-016a_treated-patients/run.sh train
#   qsub -N hope_16a_eval  -hold_jid hope_16a              experiments/EXP-016a_treated-patients/evaluate.sh
#$ -S /bin/bash
#$ -N hope_16a
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100
#$ -l tmem=48G
#$ -l h_rt=24:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
H=experiments/EXP-016a_treated-patients; C="$HOPE_ROOT/checkpoints"; E="$HOPE_ROOT/outputs/experiments"; O="$E/cohort"
PY=("$HOPE_ROOT/envs/totalseg/bin/python" -I -u $H/train016a.py); P=(--project "$HOPE_ROOT")
echo "Job ${JOB_ID:-local} task ${SGE_TASK_ID:-none} started $(date): $1"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
fail() { echo "$1 FAILED"; echo "Job finished $(date), exit status 1"; exit 1; }
[ -f "$O/READY" ] || fail "the patients are not ready (cohort.sh build): START"
case "${1:?smoke or train}" in
    smoke)
        T="$HOPE_ROOT/work/exp016a_smoke/${JOB_ID:-local}"; mkdir -p "$T"
        for w in A B C; do "${PY[@]}" train "${P[@]}" --way $w --out "$T/$w" --steps 100 --every 50 --check 60 --limit 40 || fail "TRAINING $w"; done
        rm "$T/C/DONE"; "${PY[@]}" train "${P[@]}" --way C --out "$T/C" --steps 150 --every 50 --check 60 --limit 40 || fail CONTINUING
        nvidia-smi --query-gpu=memory.used --format=csv,noheader
        "${PY[@]}" predict "${P[@]}" --out "$T/C" --to "$T/pred" --limit 5 || fail PREDICTION
        "$HOPE_PYTHON" -I -c "import csv,sys; print('\n'.join(r['case_id'] for r in csv.DictReader(open(sys.argv[1]))))" "$T/pred/cand_val/patient_scores.csv" > "$T/cases.txt"
        "$HOPE_PYTHON" -I evaluation/scorer.py --release "$O/release" --cases "$T/cases.txt" --pred "$T/pred/cand_val" --out "$T/score" --positive 1 --background-classes 2 --bootstrap 0 > /dev/null || fail SCORING
        touch "$C/EXP-016a_SMOKE_DONE"; echo "SMOKE TEST PASSED";;
    train)
        [ -f "$C/EXP-016a_SMOKE_DONE" ] || fail "the smoke test has not passed: START"
        case "$SGE_TASK_ID" in
            1|2|3) w=$(echo A B C | cut -d' ' -f"$SGE_TASK_ID"); S="${SEED:-0}"; R="EXP-016a-$w"; [ "$S" = 0 ] || R="$R-s$S"
                "${PY[@]}" train "${P[@]}" --way $w --seed "$S" --out "$C/$R" || fail TRAINING
                "${PY[@]}" predict "${P[@]}" --out "$C/$R" --to "$E/$R" || fail PREDICTION;;
            4) for s in val test; do "$HOPE_ROOT/envs/totalseg/bin/python" -I -u experiments/EXP-016_searcher/new_model.py predict "${P[@]}" --out "$C/EXP-016-new" --group "$O/group.csv" \
                --cases "$O/release/cases" --split $s --to "$E/EXP-016-cohort/cand_$s" || fail "PREDICTION ($s)"; done;;
            *) fail "unknown task: START";;
        esac;;
    *) fail "unknown step $1: START";;
esac
echo "Job finished $(date), exit status 0"
