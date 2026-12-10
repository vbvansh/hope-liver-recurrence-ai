#!/bin/bash
# Smoke test of the cross-validation runner (EXP-007) on the 4-case smoke dataset (Dataset999 in work/nnunet_smoke):
# adds 2 folds with experiments/EXP-007_five-fold-cv/make_folds.py (fold 0 unchanged), trains each fold for 1 epoch
# (nnunet_run.sh with FOLD=1, 2; ResEnc M plans, nnUNetTrainer_1epoch), predicts the test images with both folds
# together (nnunet_cv_predict.sh), and evaluates (nnunet_cv_evaluate.sh: pooled cross-validation pass marks, scores,
# probability files removed, pictures). Writes work/nnunet_smoke/CV_SMOKE_DONE; the real cross-validation trainings
# (folds > 0 on datasets other than 999) refuse to start without it. Outputs in work/nnunet_smoke/cv_runner_<job>/.
# ~15-30 min. Usage (from the repo folder): qsub experiments/nnunet_cv_smoke.sh
#$ -S /bin/bash
#$ -N hope_cv_smoke
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100|a10|l4|rtx3090
#$ -l tmem=48G
#$ -l h_rt=3:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
S="$HOPE_ROOT/work/nnunet_smoke"
ROOT="$S/cv_runner_${JOB_ID:-local}"
E=SMOKE_CV
PL=nnUNetResEncUNetMPlans
TR=nnUNetTrainer_1epoch
echo "Job $JOB_ID started $(date): cross-validation smoke test in $ROOT"
rm -f "${S:?}/CV_SMOKE_DONE"
P=$(ls -d "$S"/nnUNet_preprocessed/Dataset999_* | head -1)
"$HOPE_PYTHON" -I experiments/EXP-007_five-fold-cv/make_folds.py --preprocessed "$P" \
    --splits-csv data_pipeline/splits/v1/splits.csv --nfolds 2 || { echo "CV SMOKE TEST FAILED at the folds"; exit 1; }
for k in 1 2; do
    FOLD=$k bash experiments/nnunet_run.sh "$E" "$PL" "$TR" 999 "$S" "$ROOT" \
        || { echo "CV SMOKE TEST FAILED at training fold $k"; exit 1; }
done
NFOLDS=2 bash experiments/nnunet_cv_predict.sh "$E" "$PL" "$TR" 999 "$S" "$ROOT" \
    || { echo "CV SMOKE TEST FAILED at the test prediction"; exit 1; }
NFOLDS=2 CARD=/nonexistent bash experiments/nnunet_cv_evaluate.sh "$E" "$PL" "$TR" 999 "$S" "$ROOT" \
    || { echo "CV SMOKE TEST FAILED at the evaluation"; exit 1; }
O="$ROOT/outputs/experiments/$E"
for f in score_cv/summary.md score_test/summary.md pass_marks.json EVAL_DONE; do
    [ -e "$O/$f" ] || { echo "CV SMOKE TEST FAILED: missing $f"; exit 1; }
done
n=$(wc -l < "$O/cv_cases.txt")
[ "$n" -eq 4 ] || { echo "CV SMOKE TEST FAILED: $n cross-validation cases instead of 4"; exit 1; }
left=$(find "$ROOT" -name "*.npz" | wc -l)
[ "$left" -eq 0 ] || { echo "CV SMOKE TEST FAILED: $left probability files left"; exit 1; }
touch "$S/CV_SMOKE_DONE"
echo "CV SMOKE TEST PASSED"
echo "Job finished $(date), exit status 0"
