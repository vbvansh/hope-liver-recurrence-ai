#!/bin/bash
# CancerVerse v1 (HCC), last step: (1) apply the data lead's outline review (cancerverse/v1_relabel.py: 77 outlines ->
# class 3 ignore, 4 kept; earlier files copied once to processed/cancerverse_v1_replaced_2026-12-09/), then (2) the
# summary step (cancerverse/v1_summary.py): manifest, lesions, patients, exclusion, splits/, qc/checks.md +
# summary.md + pictures/, README.md, with every scan checked. Stops at the first failure; both steps can be rerun.
# ~20-30 min, 4 cores. Tested 9 Dec 2026 on a scratch copy (all 49 reviewed scans copied, the rest linked).
# Submit from the repo folder:  qsub data_pipeline/jobs/cancerverse_v1_finish.sh
#$ -S /bin/bash
#$ -N hope_cv_finish
#$ -pe smp 4
#$ -l tmem=2G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1 ITK_GLOBAL_DEFAULT_NUMBER_OF_THREADS=1 MPLBACKEND=Agg
echo "Job $JOB_ID started $(date)"
df -h "$HOPE_ROOT" | tail -1
"$HOPE_PYTHON" -I -u data_pipeline/cancerverse/v1_relabel.py --project "$HOPE_ROOT" | tail -1
[ "${PIPESTATUS[0]}" -eq 0 ] || { echo "RELABEL FAILED"; exit 1; }
"$HOPE_PYTHON" -I -u data_pipeline/cancerverse/v1_summary.py --project "$HOPE_ROOT" --workers 4
status=$?
echo "Job finished $(date), exit status $status"
exit $status
