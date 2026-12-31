#!/bin/bash
# One nnU-Net experiment on a GPU, the same way for every experiment (decided 30 Nov 2026): train fold 0 (= the
# official split: train 588 / validation 85) with the given plans and trainer, nnU-Net's validation with
# probabilities (--npz), then predictions with probabilities for the 170 test images (imagesTs, never used in
# training). No pass mark is chosen here: experiments/nnunet_evaluate.sh chooses the pass marks on validation and only
# then scores the test set. Resumable: training continues from checkpoint_latest (saved every 50 epochs); finished
# stages are skipped (TRAIN_DONE, PREDICT_DONE). Each experiment writes only to its own folders, so several can run
# at the same time on different GPUs.
# Cross-validation (EXP-007, 9 Dec 2026): environment variable FOLD=k (default 0) trains fold k of splits_final.json
# instead (folds 1-5 = experiments/EXP-007_five-fold-cv/make_folds.py); for k > 0 the test set is not predicted here
# (experiments/nnunet_cv_predict.sh predicts it with all folds together), and the run refuses a fold missing from
# splits_final.json (nnU-Net would silently make a random split) or, on the real datasets, a missing CV smoke test.
# Outputs: checkpoints/<EXP>/nnUNet_results/<dataset>/<trainer>__<plans>__3d_fullres/fold_<k>/ (model, validation/)
#          outputs/experiments/<EXP>/pred_test/ (test probabilities + masks)
# Usage (from the repo folder):
#   qsub -N hope_run_<exp> [-hold_jid ...] experiments/nnunet_run.sh <EXP_ID> <plans> [trainer] [dataset_id] [nnunet_base] [out_root]
#$ -S /bin/bash
#$ -N hope_nnunet_run
#$ -l gpu=true
#$ -l gpu_type=a6000
#$ -l tmem=48G
#$ -l h_rt=96:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH"
EXP="$1"; PLANS="$2"; TR="${3:-nnUNetTrainer}"; ID="${4:-501}"; FOLD="${FOLD:-0}"
BASE="${5:-$HOPE_ROOT/processed/nnunet}"; ROOT="${6:-$HOPE_ROOT}"
# published methods (EXP-016, external trainers): the way without probability files, 52 GB less per run (31 Dec 2026)
if [ -n "$nnUNet_extTrainer" ] && [ "$ID" -ge 521 ]; then bash experiments/EXP-016_searcher/train_direct.sh "$EXP" "$PLANS" "$TR" "$ID"; exit $?; fi
[ -n "$EXP" ] && [ -n "$PLANS" ] || { echo "usage: nnunet_run.sh <EXP_ID> <plans> [trainer] [dataset_id] [nnunet_base] [out_root]"; exit 1; }
export nnUNet_raw="$BASE/nnUNet_raw" nnUNet_preprocessed="$BASE/nnUNet_preprocessed"
export nnUNet_results="$ROOT/checkpoints/$EXP/nnUNet_results"
export nnUNet_compile=f nnUNet_n_proc_DA=8 OMP_NUM_THREADS=1   # torch.compile off: old compiler toolchain on CentOS 7
echo "Job $JOB_ID started $(date): $EXP, plans $PLANS, trainer $TR, dataset $ID, fold $FOLD"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
if [ "$ID" = 501 ]; then
    [ -f "$HOPE_ROOT/work/nnunet_smoke/RUNNER_SMOKE_DONE" ] || { echo "STOP: the runner smoke test has not passed"; exit 1; }
fi
NAME=$(basename "$(ls -d "$nnUNet_raw"/Dataset$(printf %03d "$ID")_* | head -1)")
P="$nnUNet_preprocessed/$NAME"
[ -f "$P/$PLANS.json" ] || { echo "STOP: plans $PLANS.json missing (run experiments/nnunet_plan.sh)"; exit 1; }
if [ "$ID" != 999 ]; then   # the smoke dataset is preprocessed by the smoke test itself (no marker)
    [ -f "$P/PREPROCESS_DONE" ] || { echo "STOP: preprocessing of dataset $ID has not finished (no PREPROCESS_DONE)"; exit 1; }
fi
NFOLD=$(python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))))" "$P/splits_final.json")
[ "$FOLD" -lt "$NFOLD" ] || { echo "STOP: fold $FOLD is not in splits_final.json ($NFOLD folds)"; exit 1; }
if [ "$FOLD" != 0 ] && [ "$ID" != 999 ]; then
    [ -f "$HOPE_ROOT/work/nnunet_smoke/CV_SMOKE_DONE" ] || { echo "STOP: the cross-validation smoke test has not passed"; exit 1; }
fi
OUT="$nnUNet_results/$NAME/${TR}__${PLANS}__3d_fullres/fold_$FOLD"
T="$ROOT/outputs/experiments/$EXP/pred_test"
NVAL=$(python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))[int(sys.argv[2])]['val']))" "$P/splits_final.json" "$FOLD")
NTEST=$(ls "$nnUNet_raw/$NAME"/imagesTs/*_0000.nii.gz | wc -l)

# 1. training + validation (skipped when TRAIN_DONE exists)
ARGS=("$ID" 3d_fullres "$FOLD" -p "$PLANS" -tr "$TR" --npz)
if [ ! -f "$OUT/TRAIN_DONE" ]; then
    if [ -f "$OUT/checkpoint_final.pth" ]; then
        echo "training finished; running the validation only"; nnUNetv2_train "${ARGS[@]}" --val || exit 1
    elif [ -f "$OUT/checkpoint_latest.pth" ]; then
        echo "continuing from checkpoint_latest"; nnUNetv2_train "${ARGS[@]}" --c || exit 1
    else
        nnUNetv2_train "${ARGS[@]}" || exit 1
    fi
    n=$(ls "$OUT"/validation/*.npz 2>/dev/null | wc -l)
    echo "validation probability files: $n / $NVAL"
    [ "$n" -eq "$NVAL" ] || { echo "VALIDATION INCOMPLETE"; exit 1; }
    touch "$OUT/TRAIN_DONE"
fi

# 2. test predictions with the final model (skipped when PREDICT_DONE exists; fold 0 only)
if [ "$FOLD" = 0 ] && [ ! -f "$T/PREDICT_DONE" ]; then
    mkdir -p "$T"
    nnUNetv2_predict -i "$nnUNet_raw/$NAME/imagesTs" -o "$T" -d "$ID" -c 3d_fullres -p "$PLANS" -tr "$TR" -f 0 \
        -chk checkpoint_final.pth --save_probabilities --continue_prediction -npp 3 -nps 3 \
        || { echo "TEST PREDICTION FAILED"; exit 1; }
    n=$(ls "$T"/*.npz 2>/dev/null | wc -l)
    echo "test probability files: $n / $NTEST"
    [ "$n" -eq "$NTEST" ] || { echo "TEST PREDICTION INCOMPLETE"; exit 1; }
    touch "$T/PREDICT_DONE"
fi
echo "Job finished $(date), exit status 0"
