#!/bin/bash
# EXP-017: where will the cancer come back? One GPU job: features of the last scans, then five-fold learning and the table.
#   qsub -N hope_e17 experiments/EXP-017_risk-map/run.sh
# Needs: EXP-016's practice encoder and the pair cache of round 2. Can be submitted again: finished pairs are skipped.
# Output: outputs/experiments/EXP-017/{features/, per_tumour.csv, summary.md}; table also in the card's results/risk_map_first.md
#$ -S /bin/bash
#$ -N hope_e17
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100|a10|rtx3090
#$ -l tmem=32G
#$ -l h_rt=8:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
H=experiments/EXP-017_risk-map; O="$HOPE_ROOT/outputs/experiments/EXP-017"; PY=("$HOPE_ROOT/envs/totalseg/bin/python" -I -u $H/risk_map.py)
echo "Job ${JOB_ID:-local} started $(date)"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
mkdir -p $H/results
"${PY[@]}" features --project "$HOPE_ROOT" --out "$O" || { echo "FEATURES FAILED"; exit 1; }
"${PY[@]}" learn --project "$HOPE_ROOT" --out "$O" --report $H/results/risk_map_first.md || { echo "LEARNING FAILED"; exit 1; }
echo "Job finished $(date), exit status 0"
