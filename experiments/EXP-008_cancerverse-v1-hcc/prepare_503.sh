#!/bin/bash
# EXP-008b: prepare nnU-Net Dataset503 (release v1.1 PVP + CancerVerse v1 training scans; made by make_inputs.py) with
# EXACTLY the plans of Dataset502 / EXP-005 (nnUNetv2_move_plans_between_datasets: same patch, network, spacing and
# CT intensity normalisation), so the only change vs EXP-005 is the extra training data. Then the dataset fingerprint
# (a record of the new data; not used for planning) and preprocessing (3d_fullres). Output:
# processed/nnunet/nnUNet_preprocessed/Dataset503_*/ (~15 GB) + PREPROCESS_DONE. CPU, ~1-2 h.
# Submit from the repo folder:  qsub experiments/EXP-008_cancerverse-v1-hcc/prepare_503.sh
#$ -S /bin/bash
#$ -N hope_prep503
#$ -pe smp 6
#$ -l tmem=6G
#$ -l h_rt=8:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH"
BASE="${1:-$HOPE_ROOT/processed/nnunet}"; NP="${NP:-6}"
export nnUNet_raw="$BASE/nnUNet_raw" nnUNet_preprocessed="$BASE/nnUNet_preprocessed"
export nnUNet_results="$HOPE_ROOT/checkpoints/nnunet_unused" nnUNet_compile=f OMP_NUM_THREADS=1
PL=nnUNetResEncUNetMPlans
echo "Job $JOB_ID started $(date): Dataset503 with the plans of Dataset502"
df -h "$HOPE_ROOT" | tail -1
R=$(ls -d "$nnUNet_raw"/Dataset503_* | head -1); NAME=$(basename "$R"); P="$nnUNet_preprocessed/$NAME"
S=$(ls -d "$nnUNet_preprocessed"/Dataset502_* | head -1)
[ -f "$R/dataset.json" ] && [ -f "$P/splits_final.json" ] || { echo "STOP: run make_inputs.py first"; exit 1; }
[ -f "$S/$PL.json" ] || { echo "STOP: Dataset502 plans missing"; exit 1; }
rm -f "${P:?}/PREPROCESS_DONE"
cp "$R/dataset.json" "$P/dataset.json"
nnUNetv2_move_plans_between_datasets -s 502 -t 503 -sp "$PL" -tp "$PL" || { echo "MOVING PLANS FAILED"; exit 1; }
python3 - "$S/$PL.json" "$P/$PL.json" <<'EOF' || exit 1
import json, sys
a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
if diff != ["dataset_name"]:
    sys.exit("STOP: plans differ from Dataset502 in %s" % diff)
print("plans identical to Dataset502 except the dataset name")
EOF
nnUNetv2_extract_fingerprint -d 503 -np "$NP" --verify_dataset_integrity || { echo "FINGERPRINT FAILED"; exit 1; }
nnUNetv2_preprocess -d 503 -plans_name "$PL" -c 3d_fullres -np "$NP" || { echo "PREPROCESSING FAILED"; exit 1; }
want=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['numTraining'])" "$R/dataset.json")
DI=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['configurations']['3d_fullres']['data_identifier'])" "$P/$PL.json")
have=$(ls "$P/$DI"/*_seg.b2nd 2>/dev/null | wc -l)
echo "preprocessed cases: $have / $want"; du -sh "$P"
[ "$have" -eq "$want" ] || { echo "PREPROCESSING INCOMPLETE"; exit 1; }
touch "$P/PREPROCESS_DONE"
df -h "$HOPE_ROOT" | tail -1
echo "Job finished $(date), exit status 0"
