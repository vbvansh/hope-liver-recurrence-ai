#!/bin/bash
# EXP-008: predict the CancerVerse v1 test scans (processed/nnunet/cancerverse_v1_test/imagesTs: every outlined scan of
# the CancerVerse TEST patients, all phases; made by make_inputs.py) with a finished single-phase model (fold 0,
# checkpoint_final). EXP-008a = the PVP-only model of EXP-005 (dataset 502, checkpoints/EXP-005); EXP-008b = the
# model trained with CancerVerse training scans (dataset 503, checkpoints/EXP-008b). Probabilities + masks go to
# outputs/experiments/<RUN_ID>/pred_cancerverse/ (PREDICT_DONE when every scan is done; resumable). ~30-60 min, 1 GPU.
# Usage (from the repo folder):
#   qsub -N hope_cvpred_<tag> [-hold_jid ...] experiments/EXP-008_cancerverse-v1-hcc/predict_cancerverse.sh <RUN_ID> <dataset_id> <model EXP> [nnunet_base] [out_root]
#$ -S /bin/bash
#$ -N hope_cv_pred
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100|a10|l4|rtx3090
#$ -l tmem=32G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH"
RUN="$1"; ID="$2"; MODEL="$3"; BASE="${4:-$HOPE_ROOT/processed/nnunet}"; ROOT="${5:-$HOPE_ROOT}"
[ -n "$RUN" ] && [ -n "$ID" ] && [ -n "$MODEL" ] || { echo "usage: predict_cancerverse.sh <RUN_ID> <dataset_id> <model EXP>"; exit 1; }
PL=nnUNetResEncUNetMPlans; TR=nnUNetTrainer
export nnUNet_raw="$BASE/nnUNet_raw" nnUNet_preprocessed="$BASE/nnUNet_preprocessed"
export nnUNet_results="$ROOT/checkpoints/$MODEL/nnUNet_results" nnUNet_compile=f OMP_NUM_THREADS=1
echo "Job $JOB_ID started $(date): $RUN = model of $MODEL (dataset $ID) on the CancerVerse v1 test scans"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
NAME=$(basename "$(ls -d "$nnUNet_raw"/Dataset$(printf %03d "$ID")_* | head -1)")
F="$nnUNet_results/$NAME/${TR}__${PL}__3d_fullres/fold_0"
[ -f "$F/TRAIN_DONE" ] && [ -f "$F/checkpoint_final.pth" ] || { echo "STOP: the model of $MODEL has not finished"; exit 1; }
IN="$BASE/cancerverse_v1_test/imagesTs"
N=$(ls "$IN"/*_0000.nii.gz 2>/dev/null | wc -l)
[ "$N" -gt 0 ] || { echo "STOP: no CancerVerse test input (run make_inputs.py)"; exit 1; }
T="$ROOT/outputs/experiments/$RUN/pred_cancerverse"
if [ ! -f "$T/PREDICT_DONE" ]; then
    mkdir -p "$T"
    nnUNetv2_predict -i "$IN" -o "$T" -d "$ID" -c 3d_fullres -p "$PL" -tr "$TR" -f 0 -chk checkpoint_final.pth \
        --save_probabilities --continue_prediction -npp 3 -nps 3 || { echo "PREDICTION FAILED"; exit 1; }
    n=$(ls "$T"/*.npz 2>/dev/null | wc -l)
    echo "CancerVerse probability files: $n / $N"
    [ "$n" -eq "$N" ] || { echo "PREDICTION INCOMPLETE"; exit 1; }
    touch "$T/PREDICT_DONE"
fi
echo "Job finished $(date), exit status 0"
