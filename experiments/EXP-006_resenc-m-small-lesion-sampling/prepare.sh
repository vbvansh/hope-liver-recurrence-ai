#!/bin/bash
# EXP-006: lesion positions and sizes for the small-lesion sampling (lesion_locations.py in this folder) for dataset 501
# (release v1.1, 4 phases): <nnUNet_preprocessed>/Dataset501_HOPELiverV11/hope_lesion_locations/<case>.pkl. ~5-15 min, CPU.
# Submit from the repo folder:  qsub -N hope_exp006_prep experiments/EXP-006_resenc-m-small-lesion-sampling/prepare.sh
#$ -S /bin/bash
#$ -N hope_exp006_prep
#$ -l tmem=6G
#$ -l h_rt=2:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
echo "Job $JOB_ID started $(date)"
status=0
"$HOPE_ROOT/envs/totalseg/bin/python" -I -u experiments/EXP-006_resenc-m-small-lesion-sampling/lesion_locations.py \
    --preprocessed "$HOPE_ROOT/processed/nnunet/nnUNet_preprocessed/Dataset501_HOPELiverV11" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
