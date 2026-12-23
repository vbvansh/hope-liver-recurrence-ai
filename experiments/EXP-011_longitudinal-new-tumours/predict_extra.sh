#!/bin/bash
# EXP-011b: predictions of a trained model on the test-only pair types (appears / gone / clean; inputs made by
# make_extra_tests.py). Same call as the test predictions of experiments/nnunet_run.sh. GPU, ~30-60 min per model.
# Output: outputs/experiments/<RUN>/pred_extra/ (+ PREDICT_DONE). Skipped when done; can be submitted again.
# Submit from the repo folder:
#   qsub -N hope_xpred_011bA -hold_jid hope_run_011bA experiments/EXP-011_longitudinal-new-tumours/predict_extra.sh A
#$ -S /bin/bash
#$ -N hope_xpred_011b
#$ -l gpu=true
#$ -l tmem=32G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH"
M="${1:?usage: predict_extra.sh <A|B> [run id] [trainer] [nnunet_base] [out_root] [images]}"
case "$M" in A) ID=511;; B) ID=512;; *) echo "model must be A or B"; exit 1;; esac
RUN="${2:-EXP-011b-$M}"; TR="${3:-nnUNetTrainer}"; BASE="${4:-$HOPE_ROOT/processed/nnunet}"; ROOT="${5:-$HOPE_ROOT}"
IN="${6:-$HOPE_ROOT/processed/nnunet/exp011b_extra}/$M"
export nnUNet_raw="$BASE/nnUNet_raw" nnUNet_preprocessed="$BASE/nnUNet_preprocessed" nnUNet_results="$ROOT/checkpoints/$RUN/nnUNet_results"
export nnUNet_compile=f OMP_NUM_THREADS=1
O="$ROOT/outputs/experiments/$RUN/pred_extra"
echo "Job $JOB_ID started $(date): $RUN on the extra test pairs"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
[ -f "$O/PREDICT_DONE" ] && { echo "already done"; exit 0; }
ls "$ROOT/checkpoints/$RUN"/nnUNet_results/*/"${TR}"__*/fold_0/TRAIN_DONE > /dev/null 2>&1 || { echo "STOP: $RUN is not trained yet"; exit 1; }
N=$(ls "$IN"/*_0000.nii.gz 2>/dev/null | wc -l); [ "$N" -gt 0 ] || { echo "STOP: no extra test inputs (make_extra_tests.py)"; exit 1; }
mkdir -p "$O"
nnUNetv2_predict -i "$IN" -o "$O" -d "$ID" -c 3d_fullres -p nnUNetResEncUNetMPlans -tr "$TR" -f 0 -chk checkpoint_final.pth \
    --save_probabilities --continue_prediction -npp 3 -nps 3 || { echo "PREDICTION FAILED"; exit 1; }
n=$(ls "$O"/*.npz 2>/dev/null | wc -l); echo "extra test probability files: $n / $N"
[ "$n" -eq "$N" ] || { echo "PREDICTION INCOMPLETE"; exit 1; }
touch "$O/PREDICT_DONE"
echo "Job finished $(date), exit status 0"
