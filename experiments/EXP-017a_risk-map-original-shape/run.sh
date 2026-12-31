#!/bin/bash
# EXP-017a: the risk map again, last scan in its original shape, every contrast phase. One GPU job (features, five-fold learning, tables).
#   qsub -N hope_17a -hold_jid hope_coh_build experiments/EXP-017a_risk-map-original-shape/run.sh
# Can be submitted again: finished pairs are skipped. Output: outputs/experiments/EXP-017a/, table in results/first.md
#$ -S /bin/bash
#$ -N hope_17a
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100|a10|rtx3090
#$ -l tmem=32G
#$ -l h_rt=10:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
H=experiments/EXP-017a_risk-map-original-shape; O="$HOPE_ROOT/outputs/experiments/EXP-017a"; PY=("$HOPE_ROOT/envs/totalseg/bin/python" -I -u $H/risk_map_a.py)
echo "Job ${JOB_ID:-local} started $(date)"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
[ -f "$HOPE_ROOT/outputs/experiments/cohort/READY" ] || { echo "STOP: the patients are not ready (EXP-016a/cohort.sh build)"; exit 1; }
mkdir -p $H/results
"${PY[@]}" features --project "$HOPE_ROOT" --out "$O" || { echo "FEATURES FAILED"; exit 1; }
"${PY[@]}" learn --project "$HOPE_ROOT" --out "$O" --report $H/results/first.md || { echo "LEARNING FAILED"; exit 1; }
echo "Job finished $(date), exit status 0"
