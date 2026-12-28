#!/bin/bash
# EXP-014 part B, step 2: paper B's judge (without own liver) trained again in five groups of the TRAINING patients, so that every
# training patient can be scored by a judge that has never seen them (judge.py --data B --fold). The first judge learned 57 % of
# the earlier scans as "later scans", where an early tumour without an outline counts as "nothing".
# One GPU per task, 0.5-1.5 h. Output: checkpoints/EXP-014/judges/B_noown_f<k>/ (DONE at the end; a finished run is skipped).
# At the end each new judge scores the 60 places of the first reading (validation patients) as a check of the picking limit:
# outputs/experiments/EXP-014/partB/check60_f<k>.csv.
#   qsub -t 1-5 experiments/EXP-014_early-tumours/judge_folds.sh
#$ -S /bin/bash
#$ -N hope_e14_judges
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100|a10|l4|rtx3090
#$ -l tmem=48G
#$ -l h_rt=12:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
k="$SGE_TASK_ID"; C="$HOPE_ROOT/checkpoints/EXP-014/judges"; O="$HOPE_ROOT/outputs/experiments/EXP-014"; PY=("$HOPE_ROOT/envs/totalseg/bin/python" -I -u)
echo "Job $JOB_ID task $k started $(date)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
mkdir -p "$C" "$O/partB"
"${PY[@]}" experiments/EXP-013_own-liver-comparison/judge.py --project "$HOPE_ROOT" --data B --variant noown --fold "$k" --out "$C" || { echo "TRAINING FAILED"; exit 1; }
"${PY[@]}" experiments/EXP-014_early-tumours/judge_places.py --judge B --models "$C/B_noown_f$k" --places "$O/reading_key/key.csv" --out "$O/partB/check60_f$k.csv" \
    || { echo "CHECK FAILED"; exit 1; }
echo "JUDGE $k READY"
echo "Job finished $(date), exit status 0"
