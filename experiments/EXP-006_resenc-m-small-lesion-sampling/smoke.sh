#!/bin/bash
# EXP-006 smoke test: the small-lesion trainer (nnUNetTrainer_SmallLesionSampling_1epoch, linked into nnU-Net) runs
# through the standard runner on the 4-case smoke dataset (Dataset999): 1 epoch, validation, test prediction,
# evaluation. Proves nnU-Net finds the trainer and that sampling, training and prediction work before the real run.
# Writes work/nnunet_smoke/EXP006_SMOKE_DONE. ~20-30 min, GPU.
# Submit from the repo folder:  qsub -N hope_exp006_smoke experiments/EXP-006_resenc-m-small-lesion-sampling/smoke.sh
#$ -S /bin/bash
#$ -N hope_exp006_smoke
#$ -l gpu=true
#$ -l tmem=32G
#$ -l h_rt=2:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
S="$HOPE_ROOT/work/nnunet_smoke"
ROOT="$S/runner_exp006_${JOB_ID:-local}"
echo "Job $JOB_ID started $(date)"
rm -f "${S:?}/EXP006_SMOKE_DONE"
[ -d "$S/nnUNet_preprocessed/Dataset999_HOPESmokeTest/hope_lesion_locations" ] || { echo "STOP: no lesion locations for Dataset999"; exit 1; }
bash experiments/nnunet_run.sh SMOKE_EXP006 nnUNetResEncUNetMPlans nnUNetTrainer_SmallLesionSampling_1epoch 999 "$S" "$ROOT" \
    || { echo "EXP-006 SMOKE TEST FAILED at training / prediction"; exit 1; }
bash experiments/nnunet_evaluate.sh SMOKE_EXP006 nnUNetResEncUNetMPlans nnUNetTrainer_SmallLesionSampling_1epoch 999 "$S" "$ROOT" \
    || { echo "EXP-006 SMOKE TEST FAILED at evaluation"; exit 1; }
touch "$S/EXP006_SMOKE_DONE"
echo "EXP-006 SMOKE TEST PASSED"
echo "Job finished $(date), exit status 0"
