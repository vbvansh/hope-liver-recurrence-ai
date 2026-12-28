#!/bin/bash
# EXP-013 test check, step 3: OPENS THE TEST ONCE (protocol: card section 8, fixed 28 Dec 2026). Everything it uses was frozen on
# development data (results/EXP-013_test_frozen_*.json: regression + pass marks). Order:
#   1. join the judge's spots with nnU-Net's marks, blind (join.py --frozen: no tumour map opened);
#   2. score nnU-Net alone; it must repeat its known test numbers exactly, otherwise the job stops before 3;
#   3. score the joined method (first look at its test results; the date and the frozen files' checksum go into OPENED; a
#      rerun is only possible with the same frozen files);
#   4. paired comparison over patients (compare.py), tables (summarise_test.py; paper B's pair types: summarise_011b.py).
# Views: A_007b (170 patients, main), A_007a (the same, 4-phase partner), B (222 main pairs = main; 234 extra pairs: appears /
# gone / clean; "any new tumour?" per pair keeps model B's own score, the judge does not decide on pairs).
# Output: outputs/experiments/EXP-013/test/ ; tables (counts only) in the card's results/EXP-013_test_*.md. CPU, ~30-60 min.
#   qsub -hold_jid hope_e13_tjudge experiments/EXP-013_own-liver-comparison/evaluate_test.sh
# Environment for the rehearsal on development cases: W, CARD, FROZEN, BOOT, JA, JB, JX, SA, SB, LA, PA7b, PA7a, KA7b, KA7a, RB, RX,
# PB, PX, KB, SPLIT_B, TEST (name of the main list).
#$ -S /bin/bash
#$ -N hope_e13_teval
#$ -pe smp 7
#$ -l tmem=4G
#$ -l h_rt=10:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
HERE=experiments/EXP-013_own-liver-comparison; PY=("$HOPE_PYTHON" -I -u); E="$HOPE_ROOT/outputs/experiments"; K="$HOPE_ROOT/work/exp013"
W="${W:-$E/EXP-013/test}"; CARD="${CARD:-$HERE/results}"; FROZEN="${FROZEN:-$HERE/results}"; BOOT="${BOOT:-2000}"; TEST="${TEST:-test}"
JA="${JA:-$W/judge/A}"; JB="${JB:-$W/judge/B}"; JX="${JX:-$W/judge/B_extra}"; SA="${SA:-$K/A_test}"; SB="${SB:-$K/B_test}"
LA="${LA:-$E/EXP-007b/test_cases.txt}"; PA7b="${PA7b:-$E/EXP-007b/candidates_test}"; PA7a="${PA7a:-$E/EXP-007a/candidates_test}"
KA7b="${KA7b:-$E/EXP-007b/score_test}"; KA7a="${KA7a:-$E/EXP-007a/score_test}"; RA="$HOPE_ROOT/processed/v1"
M="$E/EXP-011b/eval/views"; RB="${RB:-$E/EXP-011b/pair_release}"; RX="${RX:-$E/EXP-011b/extra_release}"
PB="${PB:-$M/candidates/EXP-011b-B/new_test}"; PX="${PX:-$M/candidates/EXP-011b-B/new_extra}"; KB="${KB:-$M/strict/outputs/experiments/EXP-011b-B}"
FILES=("$FROZEN"/EXP-013_test_frozen_{A_007b,A_007a,B_011b}.json)
echo "Job ${JOB_ID:-local} started $(date)"
for f in "${FILES[@]}" "$JA/DONE" "$JB/DONE" "$JX/DONE"; do [ -s "$f" ] || { echo "STOP: missing $(basename "$(dirname "$f")")/$(basename "$f")"; exit 1; }; done
SUM=$(cat "${FILES[@]}" | sha256sum | cut -c1-16)
[ -f "$W/OPENED" ] && ! grep -q "$SUM" "$W/OPENED" && { echo "STOP: the test was opened with other frozen files"; exit 1; }
mkdir -p "$W" "$CARD"

# 1. join, blind
join() {   # <folder> <view> <partner> <partner marks> <judge scores> <spots> <cases>
    "${PY[@]}" $HERE/join.py --data "${2%%_*}" --partner "$3" --partner-dir "$4" --judge-scores "$5" --spots "$6" --cases "$7" --variants noown \
        --frozen "$FROZEN/EXP-013_test_frozen_$2.json" --out "$1" --workers "${NSLOTS:-2}" || { echo "JOINING FAILED ($2)"; exit 1; }
}
join "$W/A_007b/cand" A_007b EXP-007b "$PA7b" "$JA" "$SA" "$LA"
join "$W/A_007a/cand" A_007a EXP-007a "$PA7a" "$JA" "$SA" "$LA"
join "$W/B/cand" B_011b EXP-011b-B "$PB" "$JB" "$SB" "$RB/lists/$TEST.txt"
join "$W/B/cand_extra" B_011b EXP-011b-B "$PX" "$JX" "$SB" "$RX/lists/all.txt"

# 2.-3. scoring with the frozen pass marks
mark() { "$HOPE_PYTHON" -I -c "import json,sys; print(repr(json.load(open(sys.argv[1]))['pass_marks'][sys.argv[2]][sys.argv[3]]))" "$@"; }
score() {   # <method folder> <split> <release> <case list> <candidates> <frozen file> <method> [more scorer arguments]
    local D="$1" T P; mkdir -p "$D"
    T=$(mark "$6" "$7" lesion_threshold) && P=$(mark "$6" "$7" patient_threshold) || return 1
    cp "$4" "$D/$2_cases.txt"; ln -sfn "$5" "$D/candidates_$2"
    echo "{\"lesion_threshold\": $T, \"patient_threshold\": $P, \"rule\": \"frozen on the development data\"}" > "$D/pass_marks.json"
    "${PY[@]}" evaluation/scorer.py --release "$3" --cases "$4" --pred "$5" --out "$D/score_$2" --bootstrap 0 --threshold "$T" --patient-threshold "$P" "${@:8}" \
        > /dev/null || { echo "SCORER FAILED ($7 $2)"; return 1; }
}
FA="$FROZEN/EXP-013_test_frozen_A_007b.json"; FA4="$FROZEN/EXP-013_test_frozen_A_007a.json"; FB="$FROZEN/EXP-013_test_frozen_B_011b.json"
all_of() {   # <method> <marks A_007b> <marks A_007a> <marks B> <marks B extra>
    local s pids="" ok=0 B="$W/B/strict/outputs/experiments/$1" S=(--positive 1 --background-classes 2)
    score "$W/A_007b/outputs/experiments/$1" "$TEST" "$RA" "$LA" "$2" "$FA" "$1" --positive 1 & pids="$pids $!"
    score "$W/A_007a/outputs/experiments/$1" "$TEST" "$RA" "$LA" "$3" "$FA4" "$1" --positive 1 & pids="$pids $!"
    score "$B" "$TEST" "$RB" "$RB/lists/$TEST.txt" "$4" "$FB" "$1" "${S[@]}" & pids="$pids $!"
    ( for s in appears gone clean; do score "$B" $s "$RX" "$RX/lists/$s.txt" "$5" "$FB" "$1" "${S[@]}" || exit 1; done
      score "$B" extrapair "$RX" "$RX/lists/all_pairlevel.txt" "$5" "$FB" "$1" "${S[@]}" ) & pids="$pids $!"
    for s in $pids; do wait "$s" || ok=1; done
    return $ok
}
known() {   # <my score folder> <known score folder>: nnU-Net alone must repeat its known numbers
    "$HOPE_PYTHON" -I -c "
import csv,sys; a,b=(next(csv.DictReader(open(p+'/metrics.csv'))) for p in sys.argv[1:3])
bad=[k for k in b if k in a and a[k]!=b[k] and abs(float(a[k] or 0)-float(b[k] or 0))>1e-4]
sys.exit('STOP: nnU-Net alone does not repeat its known numbers: '+', '.join(bad) if bad else 0)" "$1" "$2" || exit 1
}
all_of nnunet "$PA7b" "$PA7a" "$PB" "$PX" || exit 1
known "$W/A_007b/outputs/experiments/nnunet/score_$TEST" "$KA7b"; known "$W/A_007a/outputs/experiments/nnunet/score_$TEST" "$KA7a"
for s in $TEST ${KNOWN_EXTRA-appears gone clean extrapair}; do known "$W/B/strict/outputs/experiments/nnunet/score_$s" "$KB/score_$s"; done
echo "nnU-Net alone repeats its known numbers in every view"
[ -f "$W/OPENED" ] || echo "opened $(date), frozen files $SUM" > "$W/OPENED"
all_of joined_noown "$W/A_007b/cand/joined_noown" "$W/A_007a/cand/joined_noown" "$W/B/cand/joined_noown" "$W/B/cand_extra/joined_noown" || exit 1
echo "scoring done $(date)"

# 4. comparison and tables
pids=""
for v in A_007b A_007a; do
    "${PY[@]}" evaluation/compare.py --root "$W/$v" --exps nnunet joined_noown --splits "$TEST" --release "$RA" --bootstrap "$BOOT" --out "$W/$v/compare" > /dev/null & pids="$pids $!"
done
"${PY[@]}" evaluation/compare.py --root "$W/B/strict" --exps nnunet joined_noown --splits "$TEST" --release "$RB" --groups "$RB/lists/groups.csv" --bootstrap "$BOOT" \
    --out "$W/B/strict/compare" > /dev/null & pids="$pids $!"
for p in $pids; do wait "$p" || { echo "COMPARE FAILED"; exit 1; }; done
"${PY[@]}" $HERE/summarise_test.py --split "$TEST" --views A_007b="$W/A_007b" A_007a="$W/A_007a" B="$W/B/strict" --out "$W/summary.md" || { echo "SUMMARY FAILED"; exit 1; }
"${PY[@]}" experiments/EXP-011_longitudinal-new-tumours/summarise_011b.py --views "$W/B" --runs nnunet joined_noown --groups "$RB/lists/groups.csv" "$RX/lists/groups.csv" \
    --title "EXP-013 $TEST check, paper B: model B alone vs model B + finder and judge" --letters "model B" "+ judge" --out "$W/B/summary" --bootstrap "$BOOT" \
    || { echo "SUMMARY FAILED (B)"; exit 1; }
cp "$W/summary.md" "$CARD/EXP-013_test_summary.md"; cp "$W/B/summary/summary.md" "$CARD/EXP-013_test_B_pairs.md"
touch "$W/EVAL_DONE"
echo "TEST CHECK DONE"
echo "Job finished $(date), exit status 0"
