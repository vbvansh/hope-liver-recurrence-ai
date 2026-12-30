#!/bin/bash
# EXP-016, step 3a: every used scan pair -> one small file for the new model (new_model.py cache). CPU only, about 40 GB in all.
#   qsub -N hope_new_cache -t 1-20 experiments/EXP-016_searcher/cache.sh
# Output: outputs/experiments/round2/cache/<pair>.b2nd + .npy; finished pairs are skipped.
#$ -S /bin/bash
#$ -N hope_new_cache
#$ -pe smp 2
#$ -l tmem=4G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} started $(date)"
status=0
"$HOPE_ROOT/envs/totalseg/bin/python" -I -u experiments/EXP-016_searcher/new_model.py cache --project "$HOPE_ROOT" --task "${SGE_TASK_ID:?array task}" \
    --tasks "${SGE_TASK_LAST:-20}" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
