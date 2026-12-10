#!/bin/bash
# Cross-validation evaluation (EXP-007), the same steps as experiments/nnunet_evaluate.sh but with the pooled
# cross-validation predictions in place of the official validation set:
#   1. candidates (evaluation/candidates_from_nnunet.py) for every fold's held-out group (folds 1..NFOLDS, default 5:
#      together every train + validation patient once, from a model that never saw it) -> candidates_cv, and for the
#      test predictions of the fold ensemble (nnunet_cv_predict.sh) -> candidates_test;
#   2. pass marks chosen on the pooled cross-validation set only (lesion = best F1; patient = best specificity while
#      flagging >= 95 % of cancer patients) -> pass_marks.json;
#   3. cross-validation and test scored with exactly those pass marks (bootstrap 1000);
#   4. probability files (.npz) deleted after scoring (candidates, scores and masks kept);
#   5. pictures of found / missed / false-alarm lesions (evaluation/pictures.py).
# Split names "cv" and "test" (cv_cases.txt, score_cv, ...): evaluation/compare.py --splits cv test pairs two runs.
# Outputs: outputs/experiments/<RUN_ID>/{candidates,score}_{cv,test}/, choose_on_cv/, pass_marks.json, pictures/,
#          EVAL_DONE; small tables in experiments/EXP-007_five-fold-cv/results/<RUN_ID>_{cv,test}_*. CPU, ~1-1.5 h.
# Usage (from the repo folder):
#   qsub -N hope_cveval_<tag> -hold_jid hope_cvpred_<tag> experiments/nnunet_cv_evaluate.sh <RUN_ID> <plans> [trainer] [dataset_id] [nnunet_base] [out_root]
#$ -S /bin/bash
#$ -N hope_cv_eval
#$ -l tmem=8G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
EXP="$1"; PLANS="$2"; TR="${3:-nnUNetTrainer}"; ID="${4:-501}"
BASE="${5:-$HOPE_ROOT/processed/nnunet}"; ROOT="${6:-$HOPE_ROOT}"; NFOLDS="${NFOLDS:-5}"
CARD="${CARD:-experiments/EXP-007_five-fold-cv}"
[ -n "$EXP" ] && [ -n "$PLANS" ] || { echo "usage: nnunet_cv_evaluate.sh <RUN_ID> <plans> [trainer] [dataset_id] [nnunet_base] [out_root]"; exit 1; }
RAW="$BASE/nnUNet_raw"
NAME=$(basename "$(ls -d "$RAW"/Dataset$(printf %03d "$ID")_* | head -1)")
R="$ROOT/checkpoints/$EXP/nnUNet_results/$NAME/${TR}__${PLANS}__3d_fullres"
O="$ROOT/outputs/experiments/$EXP"
T="$O/pred_test"
REL="$HOPE_ROOT/processed/v1"
echo "Job $JOB_ID started $(date): evaluating $EXP (cross-validation, folds 1-$NFOLDS)"
for k in $(seq 1 "$NFOLDS"); do
    [ -f "$R/fold_$k/TRAIN_DONE" ] || { echo "STOP: fold $k has not finished"; exit 1; }
done
[ -f "$T/PREDICT_DONE" ] || { echo "STOP: test prediction has not finished"; exit 1; }
mkdir -p "$O"
"$HOPE_PYTHON" -I - "$BASE/nnUNet_preprocessed/$NAME/splits_final.json" "$NFOLDS" "$RAW/$NAME/imagesTs" "$O" <<'EOF' || exit 1
import json, os, sys
split, n, ts, o = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
s = json.load(open(split))
cv = [c for k in range(1, n + 1) for c in s[k]["val"]]
if len(cv) != len(set(cv)) or set(cv) != set(s[0]["train"]) | set(s[0]["val"]):
    sys.exit("STOP: the folds' validation groups do not cover the training + validation patients exactly once")
test = sorted({f[:-12] for f in os.listdir(ts) if f.endswith("_0000.nii.gz")})
for name, ids in (("cv", sorted(cv)), ("test", test)):
    with open(os.path.join(o, name + "_cases.txt"), "w") as f:
        f.write("\n".join(ids) + "\n")
print("cases: cross-validation %d, test %d" % (len(cv), len(test)))
EOF
for k in $(seq 1 "$NFOLDS"); do
    "$HOPE_PYTHON" -I -u evaluation/candidates_from_nnunet.py --npz-dir "$R/fold_$k/validation" --release "$REL" \
        --out "$O/candidates_cv" || { echo "CANDIDATES FAILED (fold $k)"; exit 1; }
done
"$HOPE_PYTHON" -I -u evaluation/candidates_from_nnunet.py --npz-dir "$T" --release "$REL" --out "$O/candidates_test" \
    || { echo "CANDIDATES FAILED (test)"; exit 1; }
for S in cv test; do
    want=$(wc -l < "$O/${S}_cases.txt"); have=$(($(wc -l < "$O/candidates_$S/patient_scores.csv") - 1))
    [ "$have" -eq "$want" ] || { echo "PATIENT SCORES INCOMPLETE ($S): $have / $want"; exit 1; }
done
# choose the pass marks on the pooled cross-validation set only
"$HOPE_PYTHON" -I -u evaluation/scorer.py --release "$REL" --cases "$O/cv_cases.txt" --pred "$O/candidates_cv" \
    --out "$O/choose_on_cv" --bootstrap 0 > /dev/null || { echo "SCORER FAILED (choosing pass marks)"; exit 1; }
read -r THR PTHR <<< "$("$HOPE_PYTHON" -I - "$O/choose_on_cv/settings.json" "$O/pass_marks.json" <<'EOF'
import json, sys
s = json.load(open(sys.argv[1]))
t, p = s["best_f1_threshold"], s["patient_threshold_for_min_sensitivity"]
note = []
if t != t:
    t = 0.5; note.append("no best-F1 threshold on the cross-validation set: lesion pass mark 0.5")
if p != p:
    p = 0.5; note.append("patient threshold undefined on the cross-validation set (one patient group empty): 0.5")
json.dump({"lesion_threshold": t, "lesion_rule": "best F1 on the pooled cross-validation predictions",
           "patient_threshold": p,
           "patient_rule": "best specificity while flagging >= 95 % of cancer patients, on the pooled cross-validation predictions",
           "scorer_version": s["scorer_version"], "notes": note}, open(sys.argv[2], "w"), indent=1)
print(repr(t), repr(p))
EOF
)"
[ -n "$PTHR" ] || { echo "PASS MARK CHOICE FAILED"; exit 1; }
echo "pass marks chosen on the cross-validation set: lesion $THR, patient $PTHR"
for S in cv test; do
    "$HOPE_PYTHON" -I -u evaluation/scorer.py --release "$REL" --cases "$O/${S}_cases.txt" --pred "$O/candidates_$S" \
        --out "$O/score_$S" --bootstrap 1000 --threshold "$THR" --patient-threshold "$PTHR" > /dev/null \
        || { echo "SCORER FAILED ($S)"; exit 1; }
    echo "$S: $(sed -n 2p "$O/score_$S/metrics.csv")"
done
if [ -d "$CARD" ]; then
    mkdir -p "$CARD/results"
    for S in cv test; do
        for f in summary.md froc.csv settings.json; do cp "$O/score_$S/$f" "$CARD/results/${EXP}_${S}_$f"; done
        sed "1s/val_/${S}_/g" "$O/score_$S/metrics.csv" > "$CARD/results/${EXP}_${S}_metrics.csv"
    done
    cp "$O/pass_marks.json" "$CARD/results/${EXP}_pass_marks.json"
fi
for k in $(seq 1 "$NFOLDS"); do rm -f "${R:?}/fold_$k"/validation/*.npz; done
rm -f "${T:?}"/*.npz
echo "probability files removed (candidates and scores kept)"
for S in cv test; do
    "$HOPE_PYTHON" -I -u evaluation/pictures.py --release "$REL" --pred "$O/candidates_$S" --score "$O/score_$S" \
        --out "$O/pictures/$S" || { echo "PICTURES FAILED ($S)"; exit 1; }
done
touch "$O/EVAL_DONE"
echo "Job finished $(date), exit status 0"
