#!/bin/bash
# EXP-013 step 2: train the judge and score the held-out cases (judge.py). One GPU per task, about 1-2 h each.
#   smoke test first (~10 min, both data sets, few cases and steps):
#     qsub -N hope_e13_smoke -hold_jid hope_e13_spots experiments/EXP-013_own-liver-comparison/judge.sh smoke
#   then all 12 runs (they refuse to start without a passed smoke test):
#     qsub -t 1-12 -hold_jid hope_e13_smoke experiments/EXP-013_own-liver-comparison/judge.sh
# Tasks 1-5 = paper A with own-liver references, patient groups 1-5; 6-10 = the same without them; 11 / 12 = paper B with /
# without them. Output: checkpoints/EXP-013/<run>/ (DONE at the end; a finished run is skipped).
#$ -S /bin/bash
#$ -N hope_e13_judge
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100|a10|l4|rtx3090
#$ -l tmem=48G
#$ -l h_rt=12:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
PY=("$HOPE_ROOT/envs/totalseg/bin/python" -I -u experiments/EXP-013_own-liver-comparison/judge.py --project "$HOPE_ROOT")
E="$HOPE_ROOT/outputs/experiments"; C="$HOPE_ROOT/checkpoints/EXP-013"; K="$HOPE_ROOT/work/exp013"
A=(--partners "EXP-007b=$E/EXP-007b/candidates_cv" "EXP-007a=$E/EXP-007a/candidates_cv")
# paper B partners: model B on the 138 main validation pairs; model B and EXP-012 on those + the clean validation pairs
V12="$E/EXP-012/eval/views/candidates"
B=(--partners "EXP-011b-B=$E/EXP-011b/eval/views/candidates/EXP-011b-B/new_val" "EXP-011b-B-all=$V12/EXP-011b-B/new_valall" "EXP-012=$V12/EXP-012/new_valall")
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} started $(date)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
if [ "${1:-}" = smoke ]; then
    rm -rf "${K:?}/smoke"; rm -f "$K/SMOKE_DONE"
    "${PY[@]}" --data A --fold 1 --variant full --steps 240 --limit 40 --out "$K/smoke" "${A[@]}" || { echo "SMOKE FAILED (A)"; exit 1; }
    "${PY[@]}" --data B --variant full --steps 240 --limit 40 --out "$K/smoke" "${B[@]}" || { echo "SMOKE FAILED (B)"; exit 1; }
    "${PY[@]}" --data B --variant noown --steps 48 --limit 20 --out "$K/smoke" "${B[@]}" || { echo "SMOKE FAILED (B noown)"; exit 1; }
    touch "$K/SMOKE_DONE"; echo "SMOKE TEST PASSED"; echo "Job finished $(date), exit status 0"; exit 0
fi
[ -f "$K/SMOKE_DONE" ] || { echo "STOP: the smoke test has not passed"; exit 1; }
t="$SGE_TASK_ID"; V=full; case "$t" in 6|7|8|9|10|12) V=noown;; esac
if [ "$t" -le 10 ]; then set -- --data A --fold $(((t - 1) % 5 + 1)) --variant $V "${A[@]}"; else set -- --data B --variant $V "${B[@]}"; fi
status=0
"${PY[@]}" --out "$C" "$@" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
