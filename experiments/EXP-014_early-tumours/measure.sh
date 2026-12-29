#!/bin/bash
# EXP-014 part A, step 1: measure.py over all pairs (797 pairs, 16 per task, ~10 min). CPU array.
#   qsub -t 1-50 experiments/EXP-014_early-tumours/measure.sh
# Part B, step 3 (1,177 pairs of training patients, darkness only, ~59 pairs per task, ~5-10 min; output measure_train/):
#   qsub -N hope_e14_mtrain -t 1-20 experiments/EXP-014_early-tumours/measure.sh --train
# Check before step 5 (119 validation pairs, marks of model B + helper, ~10 min; output measure_helper/):
#   qsub -N hope_e14_helper -t 1-10 experiments/EXP-014_early-tumours/measure.sh --helper
# A task that failed can be submitted again WITH THE SAME RANGE (the pairs of a task depend on it).
#$ -S /bin/bash
#$ -N hope_e14_measure
#$ -pe smp 2
#$ -l tmem=3G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
echo "Job $JOB_ID task $SGE_TASK_ID started $(date)"
status=0
"$HOPE_PYTHON" -I -u experiments/EXP-014_early-tumours/measure.py --project "$HOPE_ROOT" --task "$SGE_TASK_ID" --tasks "$SGE_TASK_LAST" "$@" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
