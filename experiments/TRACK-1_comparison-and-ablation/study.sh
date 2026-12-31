#!/bin/bash
# The folder of the comparative study (others/comparative_study/): one table for every scored method, folders, figures, and pictures of the
# recurrence patients (found, missed, false alarms; every method next to EXP-016). CPU. Can be submitted again after every new method.
#   qsub -N hope_study experiments/TRACK-1_comparison-and-ablation/study.sh
#   qsub -N hope_study_dw -hold_jid <evaluation job> experiments/TRACK-1_comparison-and-ablation/study.sh
# Tests: LIMIT=2 (pairs per split), OUT=<folder for the pictures>, SKIP_TABLE=1
#$ -S /bin/bash
#$ -N hope_study
#$ -pe smp 4
#$ -l tmem=4G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1 MPLBACKEND=Agg
H=experiments/TRACK-1_comparison-and-ablation; E="$HOPE_ROOT/outputs/experiments"; R2="$E/round2"; ST="$HOPE_ROOT/comparative_study"
PLOT=("$HOPE_ROOT/envs/totalseg/bin/python" -I -u $H/build_study.py --project "$HOPE_ROOT")
echo "Job ${JOB_ID:-local} started $(date)"
RUNS=(); NAMES=()
while IFS='=' read -r r n; do RUNS+=("$r"); NAMES+=("$n"); done < <("${PLOT[@]}" runs)
echo "scored: ${NAMES[*]}"
if [ -z "$SKIP_TABLE" ]; then
    "$HOPE_PYTHON" -I -u experiments/EXP-016_searcher/summarise.py --eval "$R2/eval" --release "$R2/release" --runs "${RUNS[@]}" --names "${NAMES[@]}" \
        --bootstrap 2000 --out "$R2/eval/tables/comparison" > /dev/null || { echo "TABLE FAILED"; exit 1; }
fi
"${PLOT[@]}" build || { echo "FOLDERS FAILED"; exit 1; }
RAW=$(ls -d "$HOPE_ROOT"/processed/nnunet/nnUNet_raw/Dataset521_*); V="$HOPE_ROOT/work/comparative_study_view"
for k in "${!RUNS[@]}"; do
    r="${RUNS[$k]}"; [ "$r" = EXP-016-new ] || [ "$r" = EXP-016-nnunet-map ] && continue
    D=$(for d in "$ST"/*/; do [ "$(readlink -f "$d/scores")" = "$(readlink -f "$R2/eval/$r")" ] && echo "$d"; done | head -1)
    [ -n "$D" ] || { echo "STOP: no folder for $r"; exit 1; }
    for q in EXP-016-new "$r"; do "${PLOT[@]}" view "$q" "$V" || { echo "VIEW FAILED ($q)"; exit 1; }; done
    for s in test val; do
        case $s in test) I="$RAW/imagesTs"; N=patients_test;; val) I="$RAW/imagesTr"; N=patients_validation;; esac
        "$HOPE_PYTHON" -I -u experiments/EXP-011_longitudinal-new-tumours/pair_pictures.py --view "$V" --split $s --runs EXP-016-new "$r" --names "EXP-016" "${NAMES[$k]}" \
            --release "$R2/release" --images "$I" --aligned "$E/EXP-011a/aligned" --pairs "$R2/pairs/pairs.csv" --out "${OUT:-${D%/}/figures}/$N" --workers "${NSLOTS:-2}" \
            --limit "${LIMIT:-0}" || { echo "PICTURES FAILED ($r $s)"; exit 1; }
    done
done
echo "Job finished $(date), exit status 0"
