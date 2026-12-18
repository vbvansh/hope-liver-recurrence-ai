#!/bin/bash
# EXP-011a step 2: align every pair's earlier scan onto its later scan (align_pairs.py: liver-centre start, affine +
# B-spline inside the current liver + 20 mm; warped files kept for the main set only, D7; QC row + picture per pair).
# Array job over the pairs of the sets main, other_phase, prior_not_outlined, prior_fragments_only (v1: 778 pairs,
# 10 per task = 78 tasks). Finished pairs are skipped, so a task can be submitted again.
# Output: outputs/experiments/EXP-011a/aligned/ (<pair_id>/, qc/task_<k>.csv, pictures/<pair_id>.png).
# Submit from the repo folder:  qsub -t 1-78 -tc 25 experiments/EXP-011_longitudinal-new-tumours/align_pairs.sh
# Only some versions (extra arguments go to align_pairs.py), e.g. v2 (batches 1-2: 1,130 pairs = 113 tasks):
#   qsub -t 1-113 -tc 25 experiments/EXP-011_longitudinal-new-tumours/align_pairs.sh --versions v2
#$ -S /bin/bash
#$ -N hope_exp011a_align
#$ -pe smp 4
#$ -l tmem=2G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=4 MPLBACKEND=Agg
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} started $(date)"
status=0
"$HOPE_PYTHON" -I -u experiments/EXP-011_longitudinal-new-tumours/align_pairs.py --project "$HOPE_ROOT" \
    --task "${SGE_TASK_ID:-1}" --per-task 10 --threads 4 "$@" || status=$?
echo "Job finished $(date), exit status $status"
exit $status
