#!/bin/bash
# CancerVerse v2 (all other liver-outline patients), one download batch: standardise every scan like CancerVerse v1
# (data_pipeline/cancerverse/v1_standardise.py --version v2 --batch B): liver box + 20 mm crop on a 1 mm LPS grid, HU
# clipped to [-200, 200], lesion label (1 tumour, 3 ignore fragments) and instances for outlined scans, case.json.
# Array job over the batch's scans in v2_general/scans.csv order, 25 scans per task (batch 1: 1,411 scans = 57 tasks);
# finished scans are skipped, so a task can be submitted again. Needs the batch's liver masks (cancerverse_v2_liver.sh).
# Output: processed/cancerverse_v2/ (cases/<cv_id>/, qc/{scans,lesions}_b<B>_task_<k>.csv). ~10-50 s and < 2 GB per scan.
# Submit from the repo folder:
#   qsub -t 1-57 -tc 20 -hold_jid hope_cv2_liver data_pipeline/jobs/cancerverse_v2_standardise.sh 1
#$ -S /bin/bash
#$ -N hope_cv2_std
#$ -l tmem=4G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log

source data_pipeline/jobs/project_env.sh
BATCH="${1:?usage: cancerverse_v2_standardise.sh <batch>}"
export OMP_NUM_THREADS=1 ITK_GLOBAL_DEFAULT_NUMBER_OF_THREADS=1
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} batch $BATCH started $(date)"
df -h "$HOPE_ROOT" | tail -1
status=0
"$HOPE_PYTHON" -I -u data_pipeline/cancerverse/v1_standardise.py --project "$HOPE_ROOT" --version v2 --batch "$BATCH" \
    --task "${SGE_TASK_ID:-1}" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
