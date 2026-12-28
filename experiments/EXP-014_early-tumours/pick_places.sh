#!/bin/bash
# EXP-014 part B, steps 3 + 4: dark early places of the training patients, scored by the judge that has never seen the patient,
# picked above the limit of step 1, then the 40 pictures of the second blinded reading (pick_places.py). One GPU, ~30 min.
#   qsub -hold_jid hope_e14_mtrain,hope_e14_judges experiments/EXP-014_early-tumours/pick_places.sh
# Output: outputs/experiments/EXP-014/partB/: picked.csv, reading/ (pictures + your_answers.csv), reading_key/ (do NOT open).
# After the reading (login node): python -I experiments/EXP-014_early-tumours/reading.py result --out <...>/EXP-014/partB
#$ -S /bin/bash
#$ -N hope_e14_pick
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100|a10|l4|rtx3090
#$ -l tmem=16G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
LIMIT=0.4087                      # step 1 (results/EXP-014b_step1.md), fixed before any training patient was scored
H=experiments/EXP-014_early-tumours; C="$HOPE_ROOT/checkpoints/EXP-014/judges"; O="$HOPE_ROOT/outputs/experiments/EXP-014/partB"
echo "Job $JOB_ID started $(date)"
for k in 1 2 3 4 5; do [ -f "$C/B_noown_f$k/DONE" ] || { echo "STOP: judge $k is not trained"; exit 1; }; done
"$HOPE_PYTHON" -I -u $H/pick_places.py list --out "$O" || { echo "LIST FAILED"; exit 1; }
for k in 1 2 3 4 5; do
    "$HOPE_ROOT/envs/totalseg/bin/python" -I -u $H/judge_places.py --judge B --models "$C/B_noown_f$k" --places "$O/places_f$k.csv" --out "$O/scored_f$k.csv" \
        || { echo "SCORING FAILED ($k)"; exit 1; }
done
"$HOPE_PYTHON" -I -u $H/pick_places.py pick --limit $LIMIT --out "$O" || { echo "PICKING FAILED"; exit 1; }
echo "Job finished $(date), exit status 0"
