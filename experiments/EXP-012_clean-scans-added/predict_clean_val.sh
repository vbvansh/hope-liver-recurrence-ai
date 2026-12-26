#!/bin/bash
# EXP-012: predictions on the added VALIDATION pairs (clean scan on at least one date), needed for the second pass mark
# of both models. Same call as predict_extra.sh; output pred_extraval/. GPU, ~10-15 min.
# Submit from the repo folder:
#   qsub -N hope_xval_012 -hold_jid hope_run_012 experiments/EXP-012_clean-scans-added/predict_clean_val.sh C      (new model)
#   qsub -N hope_xval_011bB -hold_jid hope_prep012 experiments/EXP-012_clean-scans-added/predict_clean_val.sh B    (model B)
#$ -S /bin/bash
#$ -N hope_xval_012
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|a100|a100_80|h100|l40s|rtx6000ada|rtx8000|a10|l4|rtx3090
#$ -l tmem=32G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
case "${1:?usage: predict_clean_val.sh <B|C>}" in B) RUN=EXP-011b-B;; C) RUN=EXP-012;; *) echo "B or C"; exit 1;; esac
OUTNAME=pred_extraval exec bash experiments/EXP-011_longitudinal-new-tumours/predict_extra.sh "$1" "$RUN" nnUNetTrainer \
    "$HOPE_ROOT/processed/nnunet" "$HOPE_ROOT" "$HOPE_ROOT/processed/nnunet/exp012_added/val"
