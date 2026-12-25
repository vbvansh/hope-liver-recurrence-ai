#!/bin/bash
# CancerVerse v2, last step, after batch 5 is standardised and every batch's outline review is recorded (decisions.csv):
#   1. v1_relabel.py --version v2: apply all outline reviews (idempotent, starts from the backup copies);
#   2. v1_summary.py --version v2: manifest / lesions / patients / exclusion tables, splits, checks on every scan,
#      qc/summary.md, check pictures, README.md; stops with exit 1 when a check fails;
#   3. patient_view.py --version v2: by_patient/ links.
# Refuses to run while a batch has no review. ~30-60 min, 8 cores.
# Submit from the repo folder:  qsub data_pipeline/jobs/cancerverse_v2_finish.sh
#$ -S /bin/bash
#$ -N hope_cv2_finish
#$ -pe smp 8
#$ -l tmem=2G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1 ITK_GLOBAL_DEFAULT_NUMBER_OF_THREADS=1 MPLBACKEND=Agg
echo "Job $JOB_ID started $(date)"
for B in 1 2 3 4 5; do
    [ -f "$HOPE_ROOT/outputs/cancerverse/v2_general/outline_check/batch_$B/decisions.csv" ] \
        || { echo "STOP: the outline review of batch $B is not recorded yet"; exit 1; }
done
"$HOPE_PYTHON" -I -u data_pipeline/cancerverse/v1_relabel.py --project "$HOPE_ROOT" --version v2 | tail -1
[ "${PIPESTATUS[0]}" -eq 0 ] || { echo "RELABEL FAILED"; exit 1; }
"$HOPE_PYTHON" -I -u data_pipeline/cancerverse/v1_summary.py --version v2 --project "$HOPE_ROOT" --workers 8 || { echo "SUMMARY FAILED"; exit 1; }
"$HOPE_PYTHON" -I -u data_pipeline/cancerverse/patient_view.py --version v2 --project "$HOPE_ROOT" | tail -1
status=${PIPESTATUS[0]}
echo "Job finished $(date), exit status $status"
exit $status
