#!/bin/bash
# EXP-016 / EXP-017, step 1: the memory map (where was cancer on any earlier scan of the patient?). CPU only.
#   links  aligns the 385 scan pairs that are missing in the patients' histories (list round2/pairs/pairs_links.csv, made by
#          memory_map.py --links; same settings and folder as all alignments; finished pairs are skipped), 10 per task
#   maps   the memory maps of every aligned pair -> outputs/experiments/round2/memory/
# Submit from the repo folder:
#   qsub -N hope_mem_links -t 1-39 -tc 25 experiments/EXP-016_searcher/memory.sh links
#   qsub -N hope_mem_maps -t 1-20 -hold_jid hope_mem_links experiments/EXP-016_searcher/memory.sh maps
#$ -S /bin/bash
#$ -N hope_memory
#$ -pe smp 4
#$ -l tmem=2G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=4 MPLBACKEND=Agg
R="$HOPE_ROOT/outputs/experiments/round2"; SETS=(main other_phase prior_not_outlined prior_fragments_only gone clean not_used)
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} started $(date): $1"
status=0
case "${1:?links or maps}" in
    links) "$HOPE_PYTHON" -I -u experiments/EXP-011_longitudinal-new-tumours/align_pairs.py --project "$HOPE_ROOT" --pairs "$R/pairs/pairs_links.csv" \
               --sets "${SETS[@]}" --store "${SETS[@]}" --task "${SGE_TASK_ID:?array task}" --per-task 10 --threads 4 || status=$?;;
    maps) "$HOPE_PYTHON" -I -u experiments/EXP-016_searcher/memory_map.py --project "$HOPE_ROOT" --task "${SGE_TASK_ID:?array task}" \
               --tasks "${SGE_TASK_LAST:-20}" --threads 4 || status=$?;;
    *) echo "unknown: $1"; status=1;;
esac
echo "Job finished $(date), exit status $status"
exit $status
