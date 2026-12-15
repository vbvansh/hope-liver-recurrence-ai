#!/bin/bash
# EXP-011a step 4: label every tumour of the later scan of each aligned main-set pair as new / already there / unsure
# (label_tumours.py, rule D4). Output: outputs/experiments/EXP-011a/labels/ (tumours.csv, pairs.csv, maps/<pair_id>/,
# summary.md). ~5 s per pair, ~1 GB. Rerunning recomputes everything (same result; re-run after the data lead's
# alignment review so pairs judged poor / unusable become unsure).
# Submit from the repo folder:  qsub experiments/EXP-011_longitudinal-new-tumours/label_tumours.sh
#$ -S /bin/bash
#$ -N hope_exp011a_labels
#$ -l tmem=4G
#$ -l h_rt=3:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
echo "Job $JOB_ID started $(date)"
status=0
"$HOPE_PYTHON" -I -u experiments/EXP-011_longitudinal-new-tumours/label_tumours.py --project "$HOPE_ROOT" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
