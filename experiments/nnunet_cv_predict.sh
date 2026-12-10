#!/bin/bash
# Cross-validation (EXP-007): test predictions with all fold models together (nnU-Net averages the folds'
# probabilities: the standard nnU-Net ensemble). Needs TRAIN_DONE of every fold 1..NFOLDS (default 5). The 170 test
# images were never used by any fold. Output: outputs/experiments/<RUN_ID>/pred_test/ (probabilities + masks,
# PREDICT_DONE); resumable (--continue_prediction). ~2 h on one GPU (5 models x 170 cases).
# Usage (from the repo folder):
#   qsub -N hope_cvpred_<tag> -hold_jid hope_cv_<tag> experiments/nnunet_cv_predict.sh <RUN_ID> <plans> [trainer] [dataset_id] [nnunet_base] [out_root]
#$ -S /bin/bash
#$ -N hope_cv_predict
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100|a10|l4|rtx3090
#$ -l tmem=32G
#$ -l h_rt=8:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH"
EXP="$1"; PLANS="$2"; TR="${3:-nnUNetTrainer}"; ID="${4:-501}"
BASE="${5:-$HOPE_ROOT/processed/nnunet}"; ROOT="${6:-$HOPE_ROOT}"; NFOLDS="${NFOLDS:-5}"
[ -n "$EXP" ] && [ -n "$PLANS" ] || { echo "usage: nnunet_cv_predict.sh <RUN_ID> <plans> [trainer] [dataset_id] [nnunet_base] [out_root]"; exit 1; }
export nnUNet_raw="$BASE/nnUNet_raw" nnUNet_preprocessed="$BASE/nnUNet_preprocessed"
export nnUNet_results="$ROOT/checkpoints/$EXP/nnUNet_results"
export nnUNet_compile=f OMP_NUM_THREADS=1
echo "Job $JOB_ID started $(date): $EXP test predictions with folds 1-$NFOLDS"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
NAME=$(basename "$(ls -d "$nnUNet_raw"/Dataset$(printf %03d "$ID")_* | head -1)")
R="$nnUNet_results/$NAME/${TR}__${PLANS}__3d_fullres"
FOLDS=$(seq 1 "$NFOLDS")
for k in $FOLDS; do
    [ -f "$R/fold_$k/TRAIN_DONE" ] || { echo "STOP: fold $k has not finished (no TRAIN_DONE)"; exit 1; }
done
T="$ROOT/outputs/experiments/$EXP/pred_test"
NTEST=$(ls "$nnUNet_raw/$NAME"/imagesTs/*_0000.nii.gz | wc -l)
if [ ! -f "$T/PREDICT_DONE" ]; then
    mkdir -p "$T"
    nnUNetv2_predict -i "$nnUNet_raw/$NAME/imagesTs" -o "$T" -d "$ID" -c 3d_fullres -p "$PLANS" -tr "$TR" -f $FOLDS \
        -chk checkpoint_final.pth --save_probabilities --continue_prediction -npp 3 -nps 3 \
        || { echo "TEST PREDICTION FAILED"; exit 1; }
    n=$(ls "$T"/*.npz 2>/dev/null | wc -l)
    echo "test probability files: $n / $NTEST"
    [ "$n" -eq "$NTEST" ] || { echo "TEST PREDICTION INCOMPLETE"; exit 1; }
    touch "$T/PREDICT_DONE"
fi
echo "Job finished $(date), exit status 0"
