#!/bin/bash
# EXP-004 (no training): (1) paired comparison of EXP-001 / EXP-002 / EXP-003 on the same patients, validation and test
# (evaluation/compare.py: bootstrap 2000 over patients + exact McNemar at each model's pass mark); (2) error study on
# validation only (error_study.py in this folder). Full tables with case ids: outputs/experiments/EXP-004/;
# small tables (counts only): this folder's results/. ~25-35 min, CPU.
# Submit from the repo folder:  qsub experiments/EXP-004_paired-comparison-error-study/run.sh
#$ -S /bin/bash
#$ -N hope_exp004
#$ -l tmem=6G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
E=experiments/EXP-004_paired-comparison-error-study
O="$HOPE_ROOT/outputs/experiments/EXP-004"
echo "Job $JOB_ID started $(date)"
for x in EXP-001 EXP-002 EXP-003; do
    [ -f "$HOPE_ROOT/outputs/experiments/$x/EVAL_DONE" ] || { echo "STOP: $x has not been evaluated"; exit 1; }
done
"$HOPE_PYTHON" -I -u evaluation/compare.py --root "$HOPE_ROOT" --exps EXP-001 EXP-002 EXP-003 --splits val test \
    --out "$O/compare" --bootstrap 2000 > /dev/null || { echo "COMPARE FAILED"; exit 1; }
"$HOPE_PYTHON" -I -u "$E/error_study.py" --root "$HOPE_ROOT" --exps EXP-001 EXP-002 EXP-003 \
    --out "$O/error_study" --results "$E/results" || { echo "ERROR STUDY FAILED"; exit 1; }
mkdir -p "$E/results"
cp "$O/compare/summary.md" "$E/results/paired_comparison.md"
cp "$O/compare/compare.csv" "$O/compare/mcnemar.csv" "$E/results/"
grep -c "" "$E/results/compare.csv" "$E/results/mcnemar.csv"
echo "Job finished $(date), exit status 0"
