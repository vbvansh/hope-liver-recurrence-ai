#!/bin/bash
# EXP-011b: build the scoring dataset and the model inputs of the test-only pair types (make_extra_tests.py), after
# their alignment. CPU, ~20 min. Submit from the repo folder:
#   qsub -hold_jid hope_exp011a_align experiments/EXP-011_longitudinal-new-tumours/make_extra_tests.sh
#$ -S /bin/bash
#$ -N hope_exp011b_extra
#$ -l tmem=6G
#$ -l h_rt=3:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
echo "Job $JOB_ID started $(date)"
status=0
"$HOPE_PYTHON" -I -u experiments/EXP-011_longitudinal-new-tumours/make_extra_tests.py --project "$HOPE_ROOT" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
