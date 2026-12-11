#!/bin/bash
# Paired comparison of evaluated experiments on the same patients (evaluation/compare.py): bootstrap over patients
# (2000 resamples) + exact McNemar over lesions at each model's own pass mark, on validation and test, every pair of
# the experiments given (the first one is the reference in the cards). Needs EVAL_DONE of each experiment.
# Full output: outputs/experiments/compare/<EXP-A>_<EXP-B>_.../; small tables (counts and statistics only, no case
# ids) copied to experiments/comparisons/<EXP-A>_<EXP-B>_.../. CPU, ~10 min per pair (2 splits).
# Submit from the repo folder:  qsub experiments/nnunet_compare.sh EXP-001 EXP-005 EXP-006
# Cross-validation runs (EXP-007: splits cv + test):  qsub experiments/nnunet_compare.sh --cv EXP-007a EXP-007b
# CancerVerse v1 test (EXP-008: split cvtest, release processed/cancerverse_v1):  ... --cancerverse EXP-008a EXP-008b
#$ -S /bin/bash
#$ -N hope_compare
#$ -l tmem=6G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
SPLITS="val test"; REL="$HOPE_ROOT/processed/v1"; MARK=EVAL_DONE
[ "$1" = --cv ] && { SPLITS="cv test"; shift; }
[ "$1" = --cancerverse ] && { SPLITS="cvtest"; REL="$HOPE_ROOT/processed/cancerverse_v1"; MARK=CV_EVAL_DONE; shift; }
[ "$#" -ge 2 ] || { echo "STOP: give at least two experiment ids, e.g. EXP-001 EXP-005"; exit 1; }
NAME=$(IFS=_; echo "$*")
O="$HOPE_ROOT/outputs/experiments/compare/$NAME"
R="experiments/comparisons/$NAME"
echo "Job $JOB_ID started $(date): $* (splits: $SPLITS)"
for x in "$@"; do
    [ -f "$HOPE_ROOT/outputs/experiments/$x/$MARK" ] || { echo "STOP: $x has not been evaluated ($MARK)"; exit 1; }
done
"$HOPE_PYTHON" -I -u evaluation/compare.py --root "$HOPE_ROOT" --release "$REL" --exps "$@" --splits $SPLITS \
    --out "$O" --bootstrap 2000 > /dev/null || { echo "COMPARE FAILED"; exit 1; }
mkdir -p "$R"
cp "$O/summary.md" "$O/compare.csv" "$O/mcnemar.csv" "$R/"
grep -c "" "$R/compare.csv" "$R/mcnemar.csv"
echo "Job finished $(date), exit status 0"
