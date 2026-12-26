#!/bin/bash
# EXP-012: score model B of EXP-011b and the new model (B trained with clean scans added) on the same pairs and compare
# them. Everything is EXP-011's evaluate_011b.sh (same scorer, views, validation pass-mark rule, bootstrap over
# patients); only the two models change. Model B's finished candidates of EXP-011b are reused.
# Extra table (view strict2): both models with a second pass mark, chosen on validation pairs that include clean scans.
# Then the result pictures (pair_pictures.sh). Output: outputs/experiments/EXP-012/{eval,pictures}/ and the card's
# results/EXP-012_* (counts only). CPU, ~1-1.5 h.
# Submit from the repo folder:
#   qsub -hold_jid hope_run_012,hope_xpred_012,hope_xval_012,hope_xval_011bB experiments/EXP-012_clean-scans-added/evaluate_012.sh
#$ -S /bin/bash
#$ -N hope_eval012
#$ -pe smp 8
#$ -l tmem=4G
#$ -l h_rt=12:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
O="$HOPE_ROOT/outputs/experiments"
export RUN_A=EXP-011b-B ID_A=512 LET_A="B" RUN_B=EXP-012 ID_B=513 LET_B="B+clean" PREFIX=EXP-012
export TITLE="EXP-012: model B (trained on pairs with tumours on both dates) vs B+clean (the same + pairs with a clean scan)"
export CAND_A="$O/EXP-011b/eval/views/candidates/EXP-011b-B" VREL="$O/EXP-012/val_all"
export OUTDIR="$O/EXP-012/eval" CARD=experiments/EXP-012_clean-scans-added/results
bash experiments/EXP-011_longitudinal-new-tumours/evaluate_011b.sh || exit 1
WHAT=012 NSLOTS=8 bash experiments/EXP-011_longitudinal-new-tumours/pair_pictures.sh || exit 1
