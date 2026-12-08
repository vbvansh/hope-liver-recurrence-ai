#!/bin/bash
# CancerVerse v1: check of the doubtful tumour outlines (data_pipeline/cancerverse/v1_outline_check.py): the 81 tumours
# partly / fully outside their crop or larger than 200 mm, measured on the native scan (share in the liver, distance,
# mean HU) with one picture each for the data lead. Output: outputs/cancerverse/v1_hcc/outline_check/. ~30-60 min, < 4 GB.
# Submit from the repo folder:  qsub data_pipeline/jobs/cancerverse_v1_outline_check.sh
#$ -S /bin/bash
#$ -N hope_cv_outlines
#$ -l tmem=8G
#$ -l h_rt=3:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
echo "Job $JOB_ID started $(date)"
status=0
"$HOPE_PYTHON" -I -u data_pipeline/cancerverse/v1_outline_check.py --project "$HOPE_ROOT" | grep -v "^scan done" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
