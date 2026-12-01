#!/bin/bash
# Smoke test of the experiment runner (nnunet_plan.sh, nnunet_run.sh, nnunet_evaluate.sh) on the 4-case smoke dataset
# (Dataset999 in work/nnunet_smoke: 2 train, 2 validation, 8 test images = 2 cases): plans the default U-Net and the
# residual-encoder L, trains each for 1 epoch (nnUNetTrainer_1epoch), predicts validation and test, chooses pass marks
# on validation, scores both and removes the probability files. Writes work/nnunet_smoke/RUNNER_SMOKE_DONE; the real
# planning and runs (dataset 501) refuse to start without it. Outputs in work/nnunet_smoke/runner_<job>/. ~20-40 min.
# Usage (from the repo folder): qsub experiments/nnunet_runner_smoke.sh
#$ -S /bin/bash
#$ -N hope_runner_smoke
#$ -l gpu=true
#$ -l gpu_type=a6000
#$ -l tmem=48G
#$ -l h_rt=3:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
S="$HOPE_ROOT/work/nnunet_smoke"
ROOT="$S/runner_${JOB_ID:-local}"
echo "Job $JOB_ID started $(date): runner smoke test in $ROOT"
rm -f "${S:?}/RUNNER_SMOKE_DONE"
bash experiments/nnunet_plan.sh 999 "$S" || { echo "RUNNER SMOKE TEST FAILED at planning"; exit 1; }
for PL in nnUNetPlans nnUNetResEncUNetLPlans; do
    E="SMOKE_$PL"
    bash experiments/nnunet_run.sh "$E" "$PL" nnUNetTrainer_1epoch 999 "$S" "$ROOT" \
        || { echo "RUNNER SMOKE TEST FAILED at training / prediction ($PL)"; exit 1; }
    bash experiments/nnunet_evaluate.sh "$E" "$PL" nnUNetTrainer_1epoch 999 "$S" "$ROOT" \
        || { echo "RUNNER SMOKE TEST FAILED at evaluation ($PL)"; exit 1; }
    O="$ROOT/outputs/experiments/$E"
    for f in score_val/summary.md score_test/summary.md pass_marks.json EVAL_DONE; do
        [ -e "$O/$f" ] || { echo "RUNNER SMOKE TEST FAILED: missing $f ($PL)"; exit 1; }
    done
    left=$(find "$ROOT" -path "*$E*" -name "*.npz" | wc -l)
    [ "$left" -eq 0 ] || { echo "RUNNER SMOKE TEST FAILED: $left probability files left ($PL)"; exit 1; }
    echo "$PL: runner OK"
done
touch "$S/RUNNER_SMOKE_DONE"
echo "RUNNER SMOKE TEST PASSED"
echo "Job finished $(date), exit status 0"
