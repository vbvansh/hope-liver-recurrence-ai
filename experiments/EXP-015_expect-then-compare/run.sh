#!/bin/bash
# EXP-015, steps 1 and 2 (expect.py), one GPU per task. Training and validation patients only, no test data.
#   smoke (~10 min): every kind of run with a few steps on a real GPU; the other jobs refuse to start without it
#   P     tasks 1-4: the predictor without one third of the training patients (1-3), without the earlier scan (4)
#   judge tasks 1-6: expect seeds 1-3, compare seeds 1-3 (they differ in the third input channel only); task 7: surprise alone
#   qsub -N hope_e15_smoke experiments/EXP-015_expect-then-compare/run.sh smoke
#   qsub -N hope_e15_P     -t 1-4 -hold_jid hope_e15_smoke experiments/EXP-015_expect-then-compare/run.sh P
#   qsub -N hope_e15_judge -t 1-7 -hold_jid hope_e15_P     experiments/EXP-015_expect-then-compare/run.sh judge
# Output: checkpoints/EXP-015/<run>/ (DONE at the end; finished runs are skipped, so a failed task can be submitted again).
#$ -S /bin/bash
#$ -N hope_e15
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100|a10|l4|rtx3090
#$ -l tmem=48G
#$ -l h_rt=12:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
E="$HOPE_ROOT/outputs/experiments"; S="$HOPE_ROOT/work/exp015_smoke"
PY=("$HOPE_ROOT/envs/totalseg/bin/python" -I -u experiments/EXP-015_expect-then-compare/expect.py --project "$HOPE_ROOT")
M=(--partners "EXP-011b-B=$E/EXP-011b/eval/views/candidates/EXP-011b-B/new_val" "EXP-011b-B-all=$E/EXP-012/eval/views/candidates/EXP-011b-B/new_valall")
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} started $(date): $1"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
case "${1:?smoke, P or judge}" in
    smoke)
        rm -rf "${S:?}"; T=(--limit 24 --out "$S")
        for x in "--part 1" "--part 2" "--part 3" "--no-earlier"; do "${PY[@]}" --what P $x --steps 60 "${T[@]}" || { echo "SMOKE FAILED (P $x)"; exit 1; }; done
        for k in expect compare; do "${PY[@]}" --what judge --kind $k --steps 60 "${T[@]}" "${M[@]}" || { echo "SMOKE FAILED ($k)"; exit 1; }; done
        "${PY[@]}" --what alone "${T[@]}" || { echo "SMOKE FAILED (alone)"; exit 1; }
        touch "$S/SMOKE_DONE"; echo "SMOKE TEST PASSED"; echo "Job finished $(date), exit status 0"; exit 0;;
    P) case $SGE_TASK_ID in [1-3]) A=(--what P --part $SGE_TASK_ID);; 4) A=(--what P --no-earlier);; *) echo "tasks 1-4"; exit 1;; esac;;
    judge) t=$SGE_TASK_ID; if [ "$t" = 7 ]; then A=(--what alone); else K=expect; [ "$t" -gt 3 ] && K=compare; A=(--what judge --kind $K --seed $(((t - 1) % 3 + 1)) "${M[@]}"); fi;;
    *) echo "unknown: $1"; exit 1;;
esac
[ -f "$S/SMOKE_DONE" ] || { echo "STOP: the smoke test has not passed"; exit 1; }
status=0
"${PY[@]}" "${A[@]}" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
