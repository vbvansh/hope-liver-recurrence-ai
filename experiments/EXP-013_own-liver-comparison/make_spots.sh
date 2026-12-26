#!/bin/bash
# EXP-013 step 1: finder + judge inputs for every development case (make_spots.py). CPU array, ~10 s per scan.
# Output: others/work/exp013/{A,B}/ (~30 GB together, temporary: deletable after the experiment). Finished cases are skipped.
# Submit from the repo folder (B after EXP-012's added pairs exist = after its preparation job):
#   qsub -t 1-20 experiments/EXP-013_own-liver-comparison/make_spots.sh A
#   qsub -t 1-40 -hold_jid hope_prep012 experiments/EXP-013_own-liver-comparison/make_spots.sh B
#$ -S /bin/bash
#$ -N hope_e13_spots
#$ -l tmem=5G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
echo "Job $JOB_ID task $SGE_TASK_ID started $(date): data $1"
status=0
"$HOPE_PYTHON" -I -u experiments/EXP-013_own-liver-comparison/make_spots.py --project "$HOPE_ROOT" --data "${1:?A or B}" \
    --task "$SGE_TASK_ID" --tasks "$SGE_TASK_LAST" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
