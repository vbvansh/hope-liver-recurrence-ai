#!/bin/bash
# More patients with a recurrence: the "is the cancer back?" pairs of every contrast phase (extra_recurrence_pairs.py, 31 Dec 2026). CPU only.
#   align  the extra pairs and the missing links of their history, 10 per task (same settings and folder as all alignments; finished ones skipped)
#   label  new / already there / unsure for every extra pair (rule D4) -> outputs/experiments/round2/labels_extra/ ; round 2's labels are not touched
# Submit from the repo folder:
#   qsub -N hope_extra_align -t 1-41 -tc 25 experiments/EXP-011_longitudinal-new-tumours/extra.sh align
#   qsub -N hope_extra_label -hold_jid hope_extra_align experiments/EXP-011_longitudinal-new-tumours/extra.sh label
#$ -S /bin/bash
#$ -N hope_extra
#$ -pe smp 4
#$ -l tmem=2G
#$ -l h_rt=8:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=4 MPLBACKEND=Agg
H=experiments/EXP-011_longitudinal-new-tumours; R="$HOPE_ROOT/outputs/experiments/round2"; SETS=(main other_phase prior_not_outlined prior_fragments_only gone clean not_used)
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} started $(date): $1"
status=0
case "${1:?align or label}" in
    align) "$HOPE_PYTHON" -I -u $H/align_pairs.py --project "$HOPE_ROOT" --pairs "$R/pairs/pairs_extra.csv" --sets "${SETS[@]}" --store "${SETS[@]}" \
               --task "${SGE_TASK_ID:?array task}" --per-task 10 --threads 4 || status=$?;;
    label) "$HOPE_PYTHON" -I -u $H/label_tumours.py --project "$HOPE_ROOT" --pairs "$R/pairs/pairs_extra_label.csv" --out "$R/labels_extra" --workers 4 || status=$?;;
    *) echo "unknown: $1"; status=1;;
esac
echo "Job finished $(date), exit status $status"
exit $status
