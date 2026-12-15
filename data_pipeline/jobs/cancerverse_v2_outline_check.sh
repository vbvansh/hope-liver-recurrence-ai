#!/bin/bash
# CancerVerse v2, one download batch: check of the doubtful tumour outlines (data_pipeline/cancerverse/v1_outline_check.py
# --version v2 --batch B; same rule as v1: tumours partly / fully outside their crop or larger than 200 mm), measured on
# the native scan (share in the liver, distance, mean HU) with one picture each for the data lead. Must run before the
# batch's raw CTs are deleted. Output: outputs/cancerverse/v2_general/outline_check/batch_<B>/. Needs the batch's
# standardised scans (cancerverse_v2_standardise.sh).
# Submit from the repo folder:  qsub -hold_jid hope_cv2_std data_pipeline/jobs/cancerverse_v2_outline_check.sh 1
#$ -S /bin/bash
#$ -N hope_cv2_outlines
#$ -l tmem=8G
#$ -l h_rt=8:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
BATCH="${1:?usage: cancerverse_v2_outline_check.sh <batch>}"
export OMP_NUM_THREADS=1
echo "Job $JOB_ID batch $BATCH started $(date)"
status=0
"$HOPE_PYTHON" -I -u data_pipeline/cancerverse/v1_outline_check.py --project "$HOPE_ROOT" --version v2 --batch "$BATCH" \
    | grep -v "^scan done"
status=${PIPESTATUS[0]}
echo "Job finished $(date), exit status $status"
exit $status
