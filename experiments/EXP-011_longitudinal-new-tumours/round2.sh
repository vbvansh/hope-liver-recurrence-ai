#!/bin/bash
# Round 2 (data lead, 30 Dec 2026: from EXP-016 on, ALL five CancerVerse batches): pairs of batches 4-5 next to round 1's.
# Pair list: outputs/experiments/round2/pairs/ (make_pairs.py with every batch: 4,612 pairs, round 1's 3,437 ids and splits
# unchanged; pairs_new_pv.csv = the 727 new pairs with both scans portal-venous). Round 1's files are not touched.
#   align  the 727 new pairs, 10 per task (same settings and same folder as round 1: pair ids are unique, finished ones skipped)
#   label  new / already there / unsure for every aligned pair of the full list -> outputs/experiments/round2/labels/
# Submit from the repo folder:
#   qsub -N hope_r2_align -t 1-73 -tc 25 experiments/EXP-011_longitudinal-new-tumours/round2.sh align
#   qsub -N hope_r2_label -hold_jid hope_r2_align experiments/EXP-011_longitudinal-new-tumours/round2.sh label
#$ -S /bin/bash
#$ -N hope_round2
#$ -pe smp 4
#$ -l tmem=2G
#$ -l h_rt=8:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=4 MPLBACKEND=Agg
H=experiments/EXP-011_longitudinal-new-tumours; R="$HOPE_ROOT/outputs/experiments/round2"; SETS=(main prior_not_outlined gone clean)
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} started $(date): $1"
status=0
case "${1:?align or label}" in
    align) "$HOPE_PYTHON" -I -u $H/align_pairs.py --project "$HOPE_ROOT" --pairs "$R/pairs/pairs_new_pv.csv" --sets "${SETS[@]}" --store "${SETS[@]}" \
               --task "${SGE_TASK_ID:?array task}" --per-task 10 --threads 4 || status=$?;;
    label) "$HOPE_PYTHON" -I -u $H/label_tumours.py --project "$HOPE_ROOT" --pairs "$R/pairs/pairs.csv" --out "$R/labels" --workers 4 || status=$?;;
    *) echo "unknown: $1"; status=1;;
esac
echo "Job finished $(date), exit status $status"
exit $status
