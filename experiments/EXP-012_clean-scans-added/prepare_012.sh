#!/bin/bash
# EXP-012: from the aligned added pairs to a dataset that is ready for training:
#   1. label maps + input links of the added pairs (EXP-011's make_extra_tests.py: --split train and --split val, both
#      scans portal-venous; doubtful alignments left out as before);
#   2. Dataset513 = Dataset512 (model B) + the added training pairs, and the validation release for the second pass
#      mark (make_dataset_513.py);
#   3. EXACTLY model B's plans (moved from Dataset512: patch, batch, network, intensity normalisation), fingerprint +
#      integrity check, preprocessing, count check, PREPROCESS_DONE.
# So the added training pairs are the only difference from model B. CPU, about 1-1.5 h, ~40 GB.
# Submit from the repo folder (after the alignment of the added pairs):
#   qsub -hold_jid hope_exp011a_align experiments/EXP-012_clean-scans-added/prepare_012.sh
#$ -S /bin/bash
#$ -N hope_prep012
#$ -pe smp 6
#$ -l tmem=6G
#$ -l h_rt=12:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH"          # python3 + nnU-Net (compute nodes have no python3 of their own)
BASE="$HOPE_ROOT/processed/nnunet"; NP="${NP:-6}"; MIN_OK="${MIN_OK:-90}"
export nnUNet_raw="$BASE/nnUNet_raw" nnUNet_preprocessed="$BASE/nnUNet_preprocessed"
export nnUNet_results="$HOPE_ROOT/checkpoints/nnunet_unused" nnUNet_compile=f OMP_NUM_THREADS=1
PL=nnUNetResEncUNetMPlans; H11=experiments/EXP-011_longitudinal-new-tumours; H12=experiments/EXP-012_clean-scans-added
OUT="$HOPE_ROOT/outputs/experiments/EXP-012"; IMG="$BASE/exp012_added"
echo "Job $JOB_ID started $(date): EXP-012 dataset"
df -h "$HOPE_ROOT" | tail -1
mkdir -p "$OUT"
for S in train val; do
    "$HOPE_PYTHON" -I -u "$H11/make_extra_tests.py" --project "$HOPE_ROOT" --split $S --pvpv-only --models B \
        --release "$OUT/${S}_added" --images "$IMG/$S" 2>&1 | tee "$OUT/${S}_added.log"
    [ "${PIPESTATUS[0]}" = 0 ] || { echo "ADDED PAIRS FAILED ($S)"; exit 1; }
    # stop when many pairs were never aligned (the alignment tasks failed), instead of training on half the data
    read -r n k < <(sed -nE "s/^$S pairs ([0-9]+), aligned with stored files ([0-9]+)$/\1 \2/p" "$OUT/${S}_added.log")
    [ -n "$n" ] && [ $((100 * k)) -ge $((MIN_OK * n)) ] || { echo "STOP: only $k of $n $S pairs are aligned"; exit 1; }
done
"$HOPE_PYTHON" -I -u "$H12/make_dataset_513.py" --project "$HOPE_ROOT" || { echo "DATASET FAILED"; exit 1; }

R=$(ls -d "$nnUNet_raw"/Dataset513_* | head -1); P="$nnUNet_preprocessed/$(basename "$R")"
S=$(ls -d "$nnUNet_preprocessed"/Dataset512_* | head -1)
[ -f "$S/$PL.json" ] || { echo "STOP: Dataset512 plans missing"; exit 1; }
rm -f "${P:?}/PREPROCESS_DONE"
cp "$R/dataset.json" "$P/dataset.json"
nnUNetv2_move_plans_between_datasets -s 512 -t 513 -sp "$PL" -tp "$PL" || { echo "MOVING PLANS FAILED"; exit 1; }
python3 - "$S/$PL.json" "$P/$PL.json" <<'EOF' || exit 1
import json, sys
a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
if diff != ["dataset_name"]:
    sys.exit("STOP: plans differ from model B's in %s" % diff)
print("plans identical to model B's except the dataset name")
EOF
nnUNetv2_extract_fingerprint -d 513 -np "$NP" --verify_dataset_integrity || { echo "FINGERPRINT FAILED"; exit 1; }
nnUNetv2_preprocess -d 513 -plans_name "$PL" -c 3d_fullres -np "$NP" || { echo "PREPROCESSING FAILED"; exit 1; }
want=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['numTraining'])" "$R/dataset.json")
DI=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['configurations']['3d_fullres']['data_identifier'])" "$P/$PL.json")
have=$(ls "$P/$DI"/*_seg.b2nd 2>/dev/null | wc -l)
echo "preprocessed cases: $have / $want, $(du -sh "$P" | cut -f1)"
[ "$have" -eq "$want" ] || { echo "PREPROCESSING INCOMPLETE"; exit 1; }
touch "$P/PREPROCESS_DONE"
df -h "$HOPE_ROOT" | tail -1
echo "Job finished $(date), exit status 0"
