#!/bin/bash
# Evaluate one nnU-Net experiment with the HOPE shared scorer (evaluation/, team rules) and the pass-mark rules of
# 30 Nov 2026, the same way for every experiment:
#   1. candidates + patient cancer scores from the validation and test probabilities;
#   2. the pass marks are chosen on VALIDATION only: lesion = best F1, patient = best specificity while flagging
#      >= 95 % of cancer patients (written to pass_marks.json);
#   3. validation and test are scored with exactly those pass marks (bootstrap 1000);
#   4. after successful scoring the large probability files (.npz) are deleted (decision 30 Nov); candidate maps,
#      scores and nnU-Net's masks are kept, so the scores can be recomputed without them;
#   5. pictures of every found, missed and false-alarm lesion for validation and test (evaluation/pictures.py,
#      decision 1 Dec) in outputs/experiments/<EXP>/pictures/.
# Outputs: outputs/experiments/<EXP>/{candidates,score}_{val,test}/, choose_on_val/, pass_marks.json, EVAL_DONE;
#          small tables (counts only) in experiments/<EXP>_*/results/{val,test}_{summary.md,metrics.csv,froc.csv,
#          settings.json} + pass_marks.json. ~15-30 min.
# Usage (from the repo folder):
#   qsub -N hope_eval_<exp> -hold_jid hope_run_<exp> experiments/nnunet_evaluate.sh <EXP_ID> <plans> [trainer] [dataset_id] [nnunet_base] [out_root]
#$ -S /bin/bash
#$ -N hope_nnunet_eval
#$ -l tmem=8G
#$ -l h_rt=4:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
EXP="$1"; PLANS="$2"; TR="${3:-nnUNetTrainer}"; ID="${4:-501}"
BASE="${5:-$HOPE_ROOT/processed/nnunet}"; ROOT="${6:-$HOPE_ROOT}"
[ -n "$EXP" ] && [ -n "$PLANS" ] || { echo "usage: nnunet_evaluate.sh <EXP_ID> <plans> [trainer] [dataset_id] [nnunet_base] [out_root]"; exit 1; }
RAW="$BASE/nnUNet_raw"
NAME=$(basename "$(ls -d "$RAW"/Dataset$(printf %03d "$ID")_* | head -1)")
OUT="$ROOT/checkpoints/$EXP/nnUNet_results/$NAME/${TR}__${PLANS}__3d_fullres/fold_0"
O="$ROOT/outputs/experiments/$EXP"
T="$O/pred_test"
REL="$HOPE_ROOT/processed/v1"
echo "Job $JOB_ID started $(date): evaluating $EXP"
[ -f "$OUT/TRAIN_DONE" ] && [ -f "$T/PREDICT_DONE" ] || { echo "STOP: training or test prediction has not finished"; exit 1; }
mkdir -p "$O"
# case lists from the nnU-Net dataset itself (fold 0 validation; imagesTs) = the official val / test lists for 501
"$HOPE_PYTHON" -I - "$BASE/nnUNet_preprocessed/$NAME/splits_final.json" "$RAW/$NAME/imagesTs" "$O" <<'EOF' || exit 1
import json, os, sys
split, ts, o = sys.argv[1:]
val = sorted(json.load(open(split))[0]["val"])
test = sorted({f[:-12] for f in os.listdir(ts) if f.endswith("_0000.nii.gz")})
for name, ids in (("val", val), ("test", test)):
    with open(os.path.join(o, name + "_cases.txt"), "w") as f:
        f.write("\n".join(ids) + "\n")
print("cases: validation %d, test %d" % (len(val), len(test)))
EOF
for S in val test; do
    if [ "$S" = val ]; then NPZ="$OUT/validation"; else NPZ="$T"; fi
    "$HOPE_PYTHON" -I -u evaluation/candidates_from_nnunet.py --npz-dir "$NPZ" --release "$REL" --out "$O/candidates_$S" \
        || { echo "CANDIDATES FAILED ($S)"; exit 1; }
    want=$(wc -l < "$O/${S}_cases.txt"); have=$(($(wc -l < "$O/candidates_$S/patient_scores.csv") - 1))
    [ "$have" -eq "$want" ] || { echo "PATIENT SCORES INCOMPLETE ($S): $have / $want"; exit 1; }
done
# choose the pass marks on validation only
"$HOPE_PYTHON" -I -u evaluation/scorer.py --release "$REL" --cases "$O/val_cases.txt" --pred "$O/candidates_val" \
    --out "$O/choose_on_val" --bootstrap 0 > /dev/null || { echo "SCORER FAILED (choosing pass marks)"; exit 1; }
read -r THR PTHR <<< "$("$HOPE_PYTHON" -I - "$O/choose_on_val/settings.json" "$O/pass_marks.json" <<'EOF'
import json, sys
s = json.load(open(sys.argv[1]))
t, p = s["best_f1_threshold"], s["patient_threshold_for_min_sensitivity"]
note = []
if t != t:
    t = 0.5; note.append("no best-F1 threshold on validation: lesion pass mark 0.5")
if p != p:
    p = 0.5; note.append("patient threshold undefined on validation (one patient group empty): 0.5")
json.dump({"lesion_threshold": t, "lesion_rule": "best F1 on validation",
           "patient_threshold": p, "patient_rule": "best specificity while flagging >= 95 % of cancer patients, on validation",
           "scorer_version": s["scorer_version"], "notes": note}, open(sys.argv[2], "w"), indent=1)
print(repr(t), repr(p))
EOF
)"
[ -n "$PTHR" ] || { echo "PASS MARK CHOICE FAILED"; exit 1; }
echo "pass marks chosen on validation: lesion $THR, patient $PTHR"
for S in val test; do
    "$HOPE_PYTHON" -I -u evaluation/scorer.py --release "$REL" --cases "$O/${S}_cases.txt" --pred "$O/candidates_$S" \
        --out "$O/score_$S" --bootstrap 1000 --threshold "$THR" --patient-threshold "$PTHR" > /dev/null \
        || { echo "SCORER FAILED ($S)"; exit 1; }
    echo "$S: $(sed -n 2p "$O/score_$S/metrics.csv")"
done
EXPDIR=$(ls -d experiments/"${EXP}"_* 2>/dev/null | head -1); PRE=""
if [ -z "$EXPDIR" ] && [ "${EXP%[a-z]}" != "$EXP" ]; then   # run ids like EXP-008b: card EXP-008_*, files EXP-008b_*
    EXPDIR=$(ls -d experiments/"${EXP%[a-z]}"_* 2>/dev/null | head -1); PRE="${EXP}_"
fi
if [ -n "$EXPDIR" ]; then
    mkdir -p "$EXPDIR/results"
    for S in val test; do
        for f in summary.md froc.csv settings.json; do cp "$O/score_$S/$f" "$EXPDIR/results/${PRE}${S}_$f"; done
        sed "1s/val_/${S}_/g" "$O/score_$S/metrics.csv" > "$EXPDIR/results/${PRE}${S}_metrics.csv"
    done
    cp "$O/pass_marks.json" "$EXPDIR/results/${PRE}pass_marks.json"
fi
rm -f "${OUT:?}"/validation/*.npz "${T:?}"/*.npz
echo "probability files removed (candidates and scores kept)"
for S in val test; do
    "$HOPE_PYTHON" -I -u evaluation/pictures.py --release "$REL" --pred "$O/candidates_$S" --score "$O/score_$S" \
        --out "$O/pictures/$S" || { echo "PICTURES FAILED ($S)"; exit 1; }
done
touch "$O/EVAL_DONE"
echo "Job finished $(date), exit status 0"
