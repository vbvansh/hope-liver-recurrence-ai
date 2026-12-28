#!/bin/bash
# EXP-014 part A, steps 2 and 3: the summary page and the 60 pictures for the blinded reading. CPU, ~5 min.
#   qsub -hold_jid hope_e14_measure experiments/EXP-014_early-tumours/finish.sh
#$ -S /bin/bash
#$ -N hope_e14_finish
#$ -l tmem=4G
#$ -l h_rt=1:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
H=experiments/EXP-014_early-tumours
echo "Job $JOB_ID started $(date)"
"$HOPE_PYTHON" -I -u $H/summarise_014.py --project "$HOPE_ROOT" --expect 797 || { echo "SUMMARY FAILED"; exit 1; }
"$HOPE_PYTHON" -I -u $H/reading.py make --project "$HOPE_ROOT" || { echo "PICTURES FAILED"; exit 1; }
echo "Job finished $(date), exit status 0"
