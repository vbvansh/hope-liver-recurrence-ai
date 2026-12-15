#!/bin/bash
# CancerVerse v2: apply the data lead's outline decisions of every reviewed batch
# (outputs/cancerverse/v2_general/outline_check/batch_*/decisions.csv, made with v1_outline_check.py --decide) to the
# standardised scans (cancerverse/v1_relabel.py --version v2): ignored outlines -> class 3, instance id 0; case.json
# records the review. Earlier files are copied once to processed/cancerverse_v2_replaced_review/ and every run starts
# from those copies, so it is rerun after each batch's review (earlier batches come out identical).
# (the review date of each batch comes from its decisions.csv)
# Submit from the repo folder:  qsub data_pipeline/jobs/cancerverse_v2_relabel.sh
#$ -S /bin/bash
#$ -N hope_cv2_relabel
#$ -l tmem=4G
#$ -l h_rt=2:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
echo "Job $JOB_ID started $(date)"
"$HOPE_PYTHON" -I -u data_pipeline/cancerverse/v1_relabel.py --project "$HOPE_ROOT" --version v2 | tail -1
status=${PIPESTATUS[0]}
echo "Job finished $(date), exit status $status"
exit $status
