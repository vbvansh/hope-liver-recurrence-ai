#!/bin/bash
# EXP-016: score any number of methods on round 2, the same way for all (recurrence first), and write one table.
#   per run: candidates (nnU-Net runs: from the saved probabilities; every other method: its finished folders cand_val / cand_test with
#   <case>_candidates.nii.gz, scores.csv, patient_scores.csv), pass mark on validation (val_passmark, strict view, best F1), scoring of
#   all validation and all test pairs with evaluation/scorer.py; then summarise.py.
# Output: outputs/experiments/round2/eval/<run>/, table in outputs/experiments/round2/eval/tables/<NAME>/ and the card's results/<NAME>.*
# Usage (repo folder): qsub [-hold_jid ...] experiments/EXP-016_searcher/evaluate.sh <NAME> "<run>[:<dataset id>]=<text for the table>" ...
#   the first run is the one the others are compared with. Nothing is deleted: the probability files (.npz) stay until the data lead removes them.
# Tests: REL, W, CANDS, LISTVAL, LISTTEST, CARD, BOOT, SPLITS, MARK can be set.
#$ -S /bin/bash
#$ -N hope_r2_eval
#$ -pe smp 6
#$ -l tmem=4G
#$ -l h_rt=12:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
HERE=experiments/EXP-016_searcher; E="$HOPE_ROOT/outputs/experiments"; REL="${REL:-$E/round2/release}"; W="${W:-$E/round2/eval}"; CARD="${CARD-$HERE/results}"
CANDS="${CANDS:-$E}"; SPLITS="${SPLITS:-val test}"; PY=("$HOPE_PYTHON" -I -u); NAME="$1"; shift
[ -n "$NAME" ] && [ $# -gt 0 ] || { echo "usage: evaluate.sh <NAME> <run>[:<id>]=<text> ..."; exit 1; }
echo "Job ${JOB_ID:-local} started $(date): $NAME, $# methods"
pick() { "$HOPE_PYTHON" -I -c "import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]; print(repr(0.5 if v!=v else v))" "$1" "$2"; }
score() { "${PY[@]}" evaluation/scorer.py --release "$REL" --cases "$1" --pred "$2" --out "$3" --positive 1 --background-classes 2 --bootstrap 0 --threshold "$4" --patient-threshold 0.5 > /dev/null; }
one() {   # <run> <dataset id or empty>
    local run=$1 id=$2 D="$W/$1" s F T L; mkdir -p "$D"
    [ -f "$D/SCORED" ] && { echo "$run: already scored"; return 0; }
    for s in $SPLITS; do
        if [ -n "$id" ]; then
            F="$E/$run/pred_test"
            if [ "$s" = val ]; then
                F=$(ls -d "$HOPE_ROOT/checkpoints/$run/nnUNet_results/Dataset${id}_"*/*__3d_fullres/fold_0 2>/dev/null | head -1)
                [ -n "$F" ] && [ -f "$F/TRAIN_DONE" ] || { echo "STOP: the training of $run has not finished"; return 1; }
                F="$F/validation"
            else [ -f "$F/PREDICT_DONE" ] || { echo "STOP: the test prediction of $run has not finished"; return 1; }; fi
            "${PY[@]}" evaluation/candidates_from_nnunet.py --npz-dir "$F" --release "$REL" --out "$CANDS/$run/cand_$s" --classes 1 --patient-classes 1 > /dev/null || { echo "CANDIDATES FAILED ($run $s)"; return 1; }
        fi
        [ -s "$CANDS/$run/cand_$s/patient_scores.csv" ] && [ -s "$CANDS/$run/cand_$s/scores.csv" ] || { echo "STOP: no candidates of $run ($s)"; return 1; }
        L="$REL/lists/$s.txt"; [ "$s" = val ] && L="${LISTVAL:-$L}"; [ "$s" = test ] && L="${LISTTEST:-$L}"
        cp "$L" "$D/cases_$s.txt"; cp "$CANDS/$run/cand_$s/patient_scores.csv" "$D/patient_$s.csv"
    done
    if [ -z "$MARK" ]; then
        grep -Fxf "$D/cases_val.txt" "$REL/lists/val_passmark.txt" > "$D/cases_passmark.txt"
        score "$D/cases_passmark.txt" "$CANDS/$run/cand_val" "$D/choose" 0.5 || { echo "SCORER FAILED ($run pass mark)"; return 1; }
        T=$(pick "$D/choose/settings.json" best_f1_threshold)
    else T=$MARK; fi
    [ -n "$T" ] || { echo "PASS MARK CHOICE FAILED ($run)"; return 1; }
    echo "{\"lesion_threshold\": $T, \"rule\": \"validation, at most 3 pairs per patient, best F1, strict view\"}" > "$D/pass_marks.json"
    for s in $SPLITS; do score "$D/cases_$s.txt" "$CANDS/$run/cand_$s" "$D/score_$s" "$T" || { echo "SCORER FAILED ($run $s)"; return 1; }; done
    touch "$D/SCORED"; echo "$run: scored, pass mark $T"
}
RUNS=(); NAMES=(); pids=""
for x in "$@"; do
    r="${x%%=*}"; id=""; case "$r" in *:*) id="${r##*:}"; r="${r%%:*}";; esac
    RUNS+=("$r"); NAMES+=("${x#*=}"); one "$r" "$id" & pids="$pids $!"
done
for p in $pids; do wait "$p" || { echo "SCORING FAILED"; exit 1; }; done
O="$W/tables/$NAME"
"${PY[@]}" $HERE/summarise.py --eval "$W" --release "$REL" --runs "${RUNS[@]}" --names "${NAMES[@]}" --splits $SPLITS --bootstrap "${BOOT:-2000}" --out "$O" || { echo "SUMMARY FAILED"; exit 1; }
if [ -n "$CARD" ]; then mkdir -p "$CARD"; cp "$O/summary.md" "$CARD/$NAME.md"; cp "$O/results.csv" "$CARD/$NAME.csv"; fi
echo "Job finished $(date), exit status 0"
