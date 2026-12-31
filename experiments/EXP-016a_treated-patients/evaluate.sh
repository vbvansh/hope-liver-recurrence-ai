#!/bin/bash
# EXP-016a, step 3 (CPU): the same evaluation as for every method (EXP-016_searcher/evaluate.sh), on the treated patients with every contrast phase.
#   qsub -N hope_16a_eval -hold_jid hope_16a experiments/EXP-016a_treated-patients/evaluate.sh
# Table: results/first.md. "(old answer)" = the same marks, but yes / no from the strongest point as in EXP-016.
#$ -S /bin/bash
#$ -N hope_16a_eval
#$ -pe smp 6
#$ -l tmem=4G
#$ -l h_rt=12:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export REL="$HOPE_ROOT/outputs/experiments/cohort/release" W="$HOPE_ROOT/outputs/experiments/cohort/eval" CARD=experiments/EXP-016a_treated-patients/results
bash experiments/EXP-016_searcher/evaluate.sh first "EXP-016-cohort=EXP-016" "EXP-016a-A=EXP-016a, way A (all patients)" "EXP-016a-B=EXP-016a, way B (only treated patients)" \
    "EXP-016a-C=EXP-016a, way C (first all, then treated)" "EXP-016a-C-points=EXP-016a, way C (old answer)"
