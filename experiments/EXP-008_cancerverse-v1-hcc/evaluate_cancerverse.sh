#!/bin/bash
# EXP-008: score a model's CancerVerse v1 test predictions (predict_cancerverse.sh) with the shared scorer, using the
# model's pass marks chosen on OUR validation set (never tuned on CancerVerse: an outside test).
#   1. candidates (evaluation/candidates_from_nnunet.py, release processed/cancerverse_v1) -> candidates_cvtest;
#   2. main result "cvtest" = each test patient's first outlined portal-venous scan (lists/first_pv.txt; one scan per
#      patient, so the bootstrap resamples independent patients); also pv_all (follow-up scans included: intervals
#      approximate, scans of a patient are not independent) and the other phases (arterial_late, arterial_early,
#      non-contrast), each scored separately;
#   3. small tables to experiments/EXP-008_cancerverse-v1-hcc/results/<RUN_ID>_cvtest*; pictures of the main set;
#      probability files removed; CV_EVAL_DONE.
# Every CancerVerse patient has HCC, so there are no no-cancer patients: patient AUROC / specificity are undefined;
# CancerVerse outlines cancer only and may miss tumours, so false alarms are an upper bound.
# Usage (from the repo folder):
#   qsub -N hope_cveval_<tag> -hold_jid hope_cvpred_<tag> experiments/EXP-008_cancerverse-v1-hcc/evaluate_cancerverse.sh <RUN_ID> <pass marks of EXP> [out_root] [lists_dir]
#$ -S /bin/bash
#$ -N hope_cv_eval8
#$ -l tmem=8G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
RUN="$1"; PM="$2"; ROOT="${3:-$HOPE_ROOT}"; L="${4:-$HOPE_ROOT/processed/nnunet/cancerverse_v1_test/lists}"
CARD="${CARD:-experiments/EXP-008_cancerverse-v1-hcc}"
[ -n "$RUN" ] && [ -n "$PM" ] || { echo "usage: evaluate_cancerverse.sh <RUN_ID> <pass marks of EXP>"; exit 1; }
REL="$HOPE_ROOT/processed/cancerverse_v1"
O="$ROOT/outputs/experiments/$RUN"; T="$O/pred_cancerverse"
echo "Job $JOB_ID started $(date): $RUN on the CancerVerse v1 test scans, pass marks of $PM"
[ -f "$T/PREDICT_DONE" ] || { echo "STOP: the CancerVerse prediction has not finished"; exit 1; }
SRC="$ROOT/outputs/experiments/$PM/pass_marks.json"
[ -f "$SRC" ] || { echo "STOP: $PM has no pass marks (pass_marks.json)"; exit 1; }
[ "$SRC" -ef "$O/pass_marks.json" ] || cp "$SRC" "$O/pass_marks.json"
read -r THR PTHR <<< "$("$HOPE_PYTHON" -I -c "import json,sys; p=json.load(open(sys.argv[1])); print(p['lesion_threshold'], p['patient_threshold'])" "$O/pass_marks.json")"
echo "pass marks from $PM (chosen on its own validation set): lesion $THR, patient $PTHR"
"$HOPE_PYTHON" -I -u evaluation/candidates_from_nnunet.py --npz-dir "$T" --release "$REL" --out "$O/candidates_cvtest" \
    || { echo "CANDIDATES FAILED"; exit 1; }
want=$(ls "$T"/*.npz | wc -l); have=$(($(wc -l < "$O/candidates_cvtest/patient_scores.csv") - 1))
[ "$have" -eq "$want" ] || { echo "PATIENT SCORES INCOMPLETE: $have / $want"; exit 1; }
cp "$L/first_pv.txt" "$O/cvtest_cases.txt"
mkdir -p "$CARD/results"
for S in main pv_all arterial_late arterial_early non-contrast; do
    if [ "$S" = main ]; then C="$O/cvtest_cases.txt"; D="$O/score_cvtest"; N=cvtest; else C="$L/$S.txt"; D="$O/score_cvtest_$S"; N="cvtest_$S"; fi
    [ -s "$C" ] || { echo "skip $S (no scans)"; continue; }
    "$HOPE_PYTHON" -I -u evaluation/scorer.py --release "$REL" --cases "$C" --pred "$O/candidates_cvtest" --out "$D" \
        --bootstrap 1000 --threshold "$THR" --patient-threshold "$PTHR" > /dev/null || { echo "SCORER FAILED ($S)"; exit 1; }
    echo "$N ($(wc -l < "$C") scans): $(sed -n 2p "$D/metrics.csv")"
    for f in summary.md froc.csv settings.json; do cp "$D/$f" "$CARD/results/${RUN}_${N}_$f"; done
    sed "1s/val_/${N}_/g" "$D/metrics.csv" > "$CARD/results/${RUN}_${N}_metrics.csv"
done
cp "$O/pass_marks.json" "$CARD/results/${RUN}_pass_marks.json"
"$HOPE_PYTHON" -I -u evaluation/pictures.py --release "$REL" --pred "$O/candidates_cvtest" --score "$O/score_cvtest" \
    --out "$O/pictures/cvtest" || { echo "PICTURES FAILED"; exit 1; }
rm -f "${T:?}"/*.npz
echo "probability files removed (candidates and scores kept)"
touch "$O/CV_EVAL_DONE"
echo "Job finished $(date), exit status 0"
