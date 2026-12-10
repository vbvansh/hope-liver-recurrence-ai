#!/bin/bash
# Cross-validation training (EXP-007): one array task per fold, task k = fold k of splits_final.json (folds 1-5 from
# experiments/EXP-007_five-fold-cv/make_folds.py; fold 0 = official split, not trained here). Each task runs
# experiments/nnunet_run.sh with FOLD=k: training (resumable from checkpoint_latest) + nnU-Net's validation of the
# held-out group with probabilities (--npz) -> fold_k/TRAIN_DONE. No test prediction here (nnunet_cv_predict.sh does it
# with all folds together). Refuses to start on the real datasets without work/nnunet_smoke/CV_SMOKE_DONE.
# Any GPU with >= 24 GB; ~1 day per fold on an A6000 (1,000 epochs x 250 steps, like EXP-001).
# Usage (from the repo folder), one array job per model:
#   qsub -t 1-5 -N hope_cv_<tag> [-hold_jid ...] experiments/nnunet_cv_run.sh <RUN_ID> <plans> [trainer] [dataset_id]
#$ -S /bin/bash
#$ -N hope_cv_run
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100
#$ -l tmem=48G
#$ -l h_rt=96:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log

[ -n "$SGE_TASK_ID" ] && [ "$SGE_TASK_ID" != undefined ] || { echo "STOP: submit as an array job (-t 1-5)"; exit 1; }
export FOLD="$SGE_TASK_ID"
bash experiments/nnunet_run.sh "$@"
