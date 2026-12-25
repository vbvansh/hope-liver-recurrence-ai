#!/bin/bash
# Result pictures of two pair models side by side (pair_pictures.py): validation and test pairs, and the test-only types
# appears / gone / clean. Works after the probability files were deleted (uses the saved candidate maps and scores).
# Output: <eval>/../pictures/{val,test,appears,gone,clean}/<folder>/*.png + index.csv (pair ids: keep on disk).
# CPU, ~10-20 min. Submit from the repo folder:
#   qsub experiments/EXP-011_longitudinal-new-tumours/pair_pictures.sh                     (EXP-011b: A vs B)
#   qsub -v WHAT=012 -hold_jid hope_eval012 experiments/EXP-011_longitudinal-new-tumours/pair_pictures.sh   (EXP-012)
# Environment for tests: SPLITS, LIMIT, OUT.
#$ -S /bin/bash
#$ -N hope_pair_pics
#$ -pe smp 4
#$ -l tmem=4G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
E="$HOPE_ROOT/outputs/experiments"; N="$HOPE_ROOT/processed/nnunet"; RAW="$N/nnUNet_raw/Dataset512_EXP011B_WithPrior"
case "${WHAT:-011}" in
    011) EV="$E/EXP-011b"; RUNS=(EXP-011b-A EXP-011b-B); NAMES=("later scan only" "with earlier scan");;
    012) EV="$E/EXP-012"; RUNS=(EXP-011b-B EXP-012); NAMES=("B before" "B with clean scans");;
    *) echo "WHAT must be 011 or 012"; exit 1;;
esac
echo "Job $JOB_ID started $(date): pictures of ${RUNS[*]}"
[ -f "$EV/eval/summary/summary.md" ] || { echo "STOP: ${RUNS[*]} have not been scored yet"; exit 1; }
OUT="${OUT:-$EV/pictures}"
for s in ${SPLITS:-val test appears gone clean}; do
    case $s in val) I="$RAW/imagesTr"; R="$E/EXP-011b/pair_release";; test) I="$RAW/imagesTs"; R="$E/EXP-011b/pair_release";;
        *) I="$N/exp011b_extra/B"; R="$E/EXP-011b/extra_release";; esac
    "$HOPE_PYTHON" -I -u experiments/EXP-011_longitudinal-new-tumours/pair_pictures.py --view "$EV/eval/views/strict" --split $s \
        --runs "${RUNS[@]}" --names "${NAMES[@]}" --release "$R" --images "$I" --aligned "$E/EXP-011a/aligned" \
        --pairs "$E/EXP-011a/pairs/pairs.csv" --out "$OUT/$s" --workers "${NSLOTS:-4}" --limit "${LIMIT:-0}" \
        || { echo "PICTURES FAILED ($s)"; exit 1; }
done
du -sh "$OUT" | cut -f1
echo "Job finished $(date), exit status 0"
