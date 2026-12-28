#!/bin/bash
# EXP-013 test check, step 0 (development data only): fix everything the test check uses, in one file per view, BEFORE any
# test scan is touched: the regression of the common score fitted on all development cases (join.py --freeze), the pass
# marks chosen on the development data (evaluate.sh), and the checksums of the judges' weights. The files are committed.
#   A_007b  673 patients, partner EXP-007b (main)     A_007a  the same, partner EXP-007a (4 phases)
#   B_011b  138 validation pairs, partner model B
# CPU, ~10 min with 2 processes. Usage (repo folder): bash experiments/EXP-013_own-liver-comparison/freeze_test.sh
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
HERE=experiments/EXP-013_own-liver-comparison; E="$HOPE_ROOT/outputs/experiments"; C="$HOPE_ROOT/checkpoints/EXP-013"; CARD="${CARD:-$HERE/results}"
for V in A_007b A_007a B_011b; do
    D="$E/EXP-013/$V/outputs/experiments"; T="$CARD/EXP-013_test_frozen_$V.json"; G=()
    [ -f "$T" ] && { echo "$V: already frozen"; continue; }
    case $V in A_*) P="EXP-${V#A_}"; PD="$E/$P/candidates_cv"; REL="$HOPE_ROOT/processed/v1"; M="$C/A_noown_f1 $C/A_noown_f2 $C/A_noown_f3 $C/A_noown_f4 $C/A_noown_f5";;
        *) P=EXP-011b-B; PD="$E/EXP-011b/eval/views/candidates/EXP-011b-B/new_val"; REL="$E/EXP-011b/pair_release"; M="$C/B_noown"; G=(--groups "$REL/lists/groups.csv");; esac
    "$HOPE_PYTHON" -I -u $HERE/join.py --project "$HOPE_ROOT" --data ${V%%_*} --partner "$P" --partner-dir "$PD" --partner-score "$D/nnunet/score_dev" \
        --cases "$D/nnunet/dev_cases.txt" --release "$REL" "${G[@]}" --variants noown --freeze "$T.part" --workers "${NSLOTS:-2}" || { echo "FREEZE FAILED ($V)"; exit 1; }
    "$HOPE_PYTHON" -I - "$T.part" "$D" "$T" $M <<'PYEOF' || { echo "FREEZE FAILED ($V)"; exit 1; }
import hashlib, json, os, sys
part, views, out, models = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
d = json.load(open(part))
mark = lambda m: {k: v for k, v in json.load(open(os.path.join(views, m, "pass_marks.json"))).items() if k.endswith("threshold")}
d["pass_marks"] = {m: mark(m) for m in ("nnunet", "joined_noown")}
d["judges_sha256"] = {os.path.basename(m): hashlib.sha256(open(os.path.join(m, "model.pt"), "rb").read()).hexdigest() for m in models}
json.dump(d, open(out, "w"), indent=1)
os.remove(part)
PYEOF
done
echo "FROZEN: $(ls "$CARD"/EXP-013_test_frozen_*.json | wc -l) of 3 files"
