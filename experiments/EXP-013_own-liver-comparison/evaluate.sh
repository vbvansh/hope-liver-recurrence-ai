#!/bin/bash
# EXP-013 step 3: join the judge with an nnU-Net model (join.py), score everything with the shared scorer, compare, table.
# Views: A_007b  paper A, 673 patients (cross-validation), partner EXP-007b (nnU-Net, the same portal-venous scan): MAIN
#        A_007a  paper A, partner EXP-007a (nnU-Net with 4 phases, the reference baseline)
#        B_011b  paper B, 138 validation pairs, partner model B of EXP-011b (strict view, targets = new tumours): MAIN
#        B_clean paper B, those pairs + the 60 clean validation pairs of EXP-012, partner model B
#        B_012   the same 198 pairs, partner EXP-012 (model B trained with clean scans)
# Per method the lesion pass mark = best F1 on the scored set (as EXP-007's cross-validation; FROC does not use it).
# No test data. Output: outputs/experiments/EXP-013/<view>/ ; small tables in the card's results/. CPU, ~1 h per view.
# Submit from the repo folder:
#   for v in A_007b A_007a B_011b B_clean B_012; do qsub -hold_jid hope_e13_judge experiments/EXP-013_own-liver-comparison/evaluate.sh $v; done
# Environment for tests: SPOTS, MODELS, OUTROOT, CASES, BOOT, CARD.
#$ -S /bin/bash
#$ -N hope_e13_eval
#$ -pe smp 7
#$ -l tmem=4G
#$ -l h_rt=10:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
HERE=experiments/EXP-013_own-liver-comparison; PY=("$HOPE_PYTHON" -I -u); E="$HOPE_ROOT/outputs/experiments"
VIEW="${1:?usage: evaluate.sh <A_007b|A_007a|B_011b|B_clean|B_012>}"; BOOT="${BOOT:-2000}"; CARD="${CARD-$HERE/results}"
W="${OUTROOT:-$E/EXP-013}/$VIEW"; R="$W/outputs/experiments"; SCORE=(--positive 1); GROUPS_ARG=(); JOIN_ARG=()
case "$VIEW" in
    A_007b|A_007a) DATA=A; P="EXP-${VIEW#A_}"; PD="$E/$P/candidates_cv"; REL="$HOPE_ROOT/processed/v1"; C="$E/$P/cv_cases.txt"; PM="$C";;
    B_011b) DATA=B; P=EXP-011b-B; PD="$E/EXP-011b/eval/views/candidates/EXP-011b-B/new_val"; REL="$E/EXP-011b/pair_release"
        C="$REL/lists/val.txt"; PM="$REL/lists/val_passmark.txt";;
    B_clean|B_012) DATA=B; P=EXP-012; M=EXP-012; [ "$VIEW" = B_clean ] && { P=EXP-011b-B-all; M=EXP-011b-B; }
        PD="$E/EXP-012/eval/views/candidates/$M/new_valall"; REL="$E/EXP-012/val_all"; C="$W/all_val.txt"
        PM="$REL/lists/val_passmark.txt"; mkdir -p "$W"; tail -n +2 "$REL/manifest.csv" | cut -d, -f1 | sort > "$C";;
    *) echo "unknown view $VIEW"; exit 1;;
esac
C="${CASES:-$C}"; [ -n "${CASES:-}" ] && PM="$CASES"
if [ "$DATA" = B ]; then G="$REL/lists/groups.csv"; SCORE+=(--background-classes 2); GROUPS_ARG=(--groups "$G"); JOIN_ARG=(--groups "$G"); fi
echo "Job ${JOB_ID:-local} started $(date): $VIEW, partner $P, $(wc -l < "$C") cases"
[ -s "$PD/scores.csv" ] && [ -s "$C" ] || { echo "STOP: partner marks or case list missing"; exit 1; }
mkdir -p "$R"

score() {   # <method> <candidate folder>: pass mark on the pass-mark list, then every case
    local O="$R/$1"; mkdir -p "$O"
    ln -sfn "$2" "$O/candidates_dev"; cp "$C" "$O/dev_cases.txt"
    "${PY[@]}" evaluation/scorer.py --release "$REL" --cases "$PM" --pred "$2" --out "$O/choose" "${SCORE[@]}" --bootstrap 0 > /dev/null || return 1
    local T; T=$("$HOPE_PYTHON" -I -c "
import json,sys; s=json.load(open(sys.argv[1])); v=lambda x: 0.5 if x!=x else x; t,p=v(s['best_f1_threshold']),v(s['patient_threshold_for_min_sensitivity'])
json.dump({'lesion_threshold':t,'patient_threshold':p,'rule':'best F1 on the scored development cases'},open(sys.argv[2],'w'),indent=1); print(repr(t),repr(p))" \
        "$O/choose/settings.json" "$O/pass_marks.json") || return 1
    "${PY[@]}" evaluation/scorer.py --release "$REL" --cases "$C" --pred "$2" --out "$O/score_dev" "${SCORE[@]}" --bootstrap 0 \
        --threshold "${T% *}" --patient-threshold "${T#* }" > /dev/null || return 1
}
score nnunet "$PD" || { echo "SCORER FAILED (nnunet)"; exit 1; }
"${PY[@]}" "$HERE/join.py" --project "$HOPE_ROOT" --data $DATA --partner "$P" --partner-dir "$PD" --partner-score "$R/nnunet/score_dev" \
    --cases "$C" --release "$REL" "${JOIN_ARG[@]}" --out "$W/cand" --workers "${NSLOTS:-4}" ${SPOTS:+--spots "$SPOTS"} ${MODELS:+--models "$MODELS"} \
    || { echo "JOINING FAILED"; exit 1; }
pids=""; for m in joined_full joined_noown rescored_full judge_full judge_noown; do score $m "$W/cand/$m" & pids="$pids $!"; done
for p in $pids; do wait "$p" || { echo "SCORER FAILED"; exit 1; }; done
echo "scoring done $(date)"
pids=""
for q in "nnunet joined_full" "joined_noown joined_full" "rescored_full joined_full" "nnunet rescored_full" "judge_noown judge_full"; do
    "${PY[@]}" evaluation/compare.py --root "$W" --exps $q --splits dev --release "$REL" "${GROUPS_ARG[@]}" --bootstrap "$BOOT" \
        --out "$W/compare/${q/ /_vs_}" > /dev/null & pids="$pids $!"
done
for p in $pids; do wait "$p" || { echo "COMPARE FAILED"; exit 1; }; done
"${PY[@]}" "$HERE/summarise_013.py" --view "$W" --name "$VIEW" --partner "$P" --out "$W/summary.md" || { echo "SUMMARY FAILED"; exit 1; }
[ -n "$CARD" ] && mkdir -p "$CARD" && cp "$W/summary.md" "$CARD/EXP-013_$VIEW.md" && cp "$W/cand/join_$DATA.json" "$CARD/EXP-013_${VIEW}_join.json"
touch "$W/EVAL_DONE"
echo "Job finished $(date), exit status 0"
