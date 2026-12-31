#!/bin/bash
# EXP-016a / EXP-017a, step 1 (CPU): the treated patients with every contrast phase. After the labels of the extra pairs (EXP-011/extra.sh label):
#   maps   memory maps of the extra pairs' patients -> outputs/experiments/round2/memory_extra/ (the old maps are not touched), array
#   build  cohort.py (lists, the scorer's view) and the training files of the extra pairs (round2/cache, finished ones are skipped)
# Submit from the repo folder:
#   qsub -N hope_coh_maps  -hold_jid hope_extra_label -t 1-8 experiments/EXP-016a_treated-patients/cohort.sh maps
#   qsub -N hope_coh_build -hold_jid hope_coh_maps          experiments/EXP-016a_treated-patients/cohort.sh build
#$ -S /bin/bash
#$ -N hope_cohort
#$ -pe smp 4
#$ -l tmem=3G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=4
R="$HOPE_ROOT/outputs/experiments/round2"; O="$HOPE_ROOT/outputs/experiments/cohort"; H=experiments/EXP-016a_treated-patients
echo "Job ${JOB_ID:-local} task ${SGE_TASK_ID:-none} started $(date): $1"
fail() { echo "$1 FAILED"; echo "Job finished $(date), exit status 1"; exit 1; }
case "${1:?maps or build}" in
    maps)
        [ -f "$R/labels_extra/pairs.csv" ] || fail "the labels of the extra pairs are missing: START"
        IDS=$("$HOPE_PYTHON" -I -c "import sys,pandas as pd; x=pd.read_csv(sys.argv[1],dtype=str).drop_duplicates('patient').sort_values('patient'); print(' '.join(x.pair_id[int(sys.argv[2])-1::int(sys.argv[3])]))" \
              "$R/pairs/pairs_extra_label.csv" "${SGE_TASK_ID:?array task}" "${SGE_TASK_LAST:-8}")
        "$HOPE_PYTHON" -I -u experiments/EXP-016_searcher/memory_map.py --project "$HOPE_ROOT" --only-patients-of $IDS --out "$R/memory_extra" --task "$SGE_TASK_ID" --threads 4 || fail MAPS;;
    build)
        "$HOPE_PYTHON" -I -u $H/cohort.py --project "$HOPE_ROOT" || fail COHORT
        "$HOPE_ROOT/envs/totalseg/bin/python" -I -u experiments/EXP-016_searcher/new_model.py cache --project "$HOPE_ROOT" --group "$O/extra.csv" --cases "$O/release/cases" \
            --memory "$R/memory_extra" --cache "$R/cache" || fail CACHE
        touch "$O/READY"; echo "COHORT READY";;
    *) fail "unknown step $1: START";;
esac
echo "Job finished $(date), exit status 0"
