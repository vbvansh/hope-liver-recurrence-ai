#!/bin/bash
# Build datasets of the team data folder (default: CancerVerse, the other five are built already and may be uploading):
# release/team_repository.py --only <names> --hash, then the top README with all datasets. Needs CancerVerse v2's finish job
# (all checks passed). Hashes CancerVerse's second part (~66 GB). ~20-40 min.
# Submit from the repo folder:  qsub [-hold_jid hope_cv2_finish] data_pipeline/jobs/team_repository.sh
#$ -S /bin/bash
#$ -N hope_team_repo
#$ -pe smp 4
#$ -l tmem=2G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
echo "Job $JOB_ID started $(date)"
grep -q 'PASS' "$HOPE_ROOT/processed/cancerverse_v2/qc/checks.md" 2>/dev/null || { echo "STOP: CancerVerse v2 is not finished"; exit 1; }
status=0
"$HOPE_PYTHON" -I -u data_pipeline/release/team_repository.py --project "$HOPE_ROOT" --only ${@:-CancerVerse} --hash --workers 8 || status=$?
echo "Job finished $(date), exit status $status"
exit $status
