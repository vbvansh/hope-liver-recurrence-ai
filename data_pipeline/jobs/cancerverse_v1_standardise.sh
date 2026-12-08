#!/bin/bash
# CancerVerse v1 (HCC): standardise every scan like our releases (data_pipeline/cancerverse/v1_standardise.py):
# liver box + 20 mm crop on a 1 mm LPS grid, HU clipped to [-200, 200], lesion label (1 tumour, 3 ignore fragments)
# and instances for outlined scans, case.json. Array job over outputs/cancerverse/v1_hcc/scans.csv, 25 scans per task
# (70 tasks); finished scans are skipped, so a task can be submitted again. Output: processed/cancerverse_v1/
# (cases/<cv_id>/, qc/{scans,lesions}_task_<k>.csv). ~15-30 s and < 2 GB per scan (tested on 3 scans, 7 Dec 2026).
# Submit from the repo folder:  qsub -t 1-70 -tc 20 data_pipeline/jobs/cancerverse_v1_standardise.sh
#$ -S /bin/bash
#$ -N hope_cv_std
#$ -l tmem=4G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1 ITK_GLOBAL_DEFAULT_NUMBER_OF_THREADS=1
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} started $(date)"
df -h "$HOPE_ROOT" | tail -1
status=0
"$HOPE_PYTHON" -I -u data_pipeline/cancerverse/v1_standardise.py --project "$HOPE_ROOT" --task "${SGE_TASK_ID:-1}" \
    || status=$?
echo "Job finished $(date), exit status $status"
exit $status
