#!/bin/bash
# EXP-011b: prepare the two nnU-Net datasets made by make_pair_datasets.py so that model A (Dataset511: later scan,
# 1 channel) and model B (Dataset512: later scan + earlier scan aligned onto it, 2 channels) differ ONLY in the extra
# channel (decision C4, 16 Dec 2026):
#   1. fingerprints of both (+ nnU-Net's dataset integrity check);
#   2. ResEnc M plans for both (nnUNetPlannerResEncM, as EXP-005 / EXP-007);
#   3. harmonise_plans.py: B's 3d_fullres := A's (patch, batch, spacing, network), keeping B's own CT normalisation of
#      its two channels (nnU-Net's original B plans kept as nnUNetResEncUNetMPlans.planned_by_nnunet.json);
#   4. preprocessing of both (3d_fullres), count check, PREPROCESS_DONE in each preprocessed folder.
# The splits (splits_final.json, fold 0 = the pair split) come from make_pair_datasets.py and are not touched.
# Output: <base>/nnUNet_preprocessed/Dataset511_*/, Dataset512_*/. CPU, about 1-3 h for v1 + v2 pairs.
# Submit from the repo folder:
#   qsub experiments/EXP-011_longitudinal-new-tumours/prepare_011b.sh                 (real: processed/nnunet)
#   qsub experiments/EXP-011_longitudinal-new-tumours/prepare_011b.sh <nnunet_base>   (e.g. the smoke test folder)
#$ -S /bin/bash
#$ -N hope_prep011b
#$ -pe smp 6
#$ -l tmem=6G
#$ -l h_rt=12:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH"
BASE="${1:-$HOPE_ROOT/processed/nnunet}"; NP="${NP:-6}"
export nnUNet_raw="$BASE/nnUNet_raw" nnUNet_preprocessed="$BASE/nnUNet_preprocessed"
export nnUNet_results="$HOPE_ROOT/checkpoints/nnunet_unused" nnUNet_compile=f OMP_NUM_THREADS=1
PL=nnUNetResEncUNetMPlans
HERE=experiments/EXP-011_longitudinal-new-tumours
echo "Job $JOB_ID started $(date): EXP-011b datasets 511 (A) + 512 (B) in $(basename "$BASE")"
df -h "$HOPE_ROOT" | tail -1
for ID in 511 512; do
    R=$(ls -d "$nnUNet_raw"/Dataset${ID}_* 2>/dev/null | head -1); P="$nnUNet_preprocessed/$(basename "$R")"
    [ -n "$R" ] && [ -f "$R/dataset.json" ] && [ -f "$P/splits_final.json" ] \
        || { echo "STOP: Dataset$ID missing: run make_pair_datasets.py first"; exit 1; }
    rm -f "${P:?}/PREPROCESS_DONE"
    cp "$R/dataset.json" "$P/dataset.json"
done
PA=$(ls -d "$nnUNet_preprocessed"/Dataset511_*); PB=$(ls -d "$nnUNet_preprocessed"/Dataset512_*)
nnUNetv2_extract_fingerprint -d 511 512 -np "$NP" --verify_dataset_integrity || { echo "FINGERPRINT FAILED"; exit 1; }
nnUNetv2_plan_experiment -d 511 -pl nnUNetPlannerResEncM || { echo "PLANNING A FAILED"; exit 1; }
nnUNetv2_plan_experiment -d 512 -pl nnUNetPlannerResEncM || { echo "PLANNING B FAILED"; exit 1; }
python3 "$HERE/harmonise_plans.py" "$PA/$PL.json" "$PB/$PL.json" || { echo "HARMONISING FAILED"; exit 1; }
nnUNetv2_preprocess -d 511 512 -plans_name "$PL" -c 3d_fullres -np "$NP" || { echo "PREPROCESSING FAILED"; exit 1; }
ok=1
for P in "$PA" "$PB"; do
    R="$nnUNet_raw/$(basename "$P")"
    want=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['numTraining'])" "$R/dataset.json")
    DI=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['configurations']['3d_fullres']['data_identifier'])" "$P/$PL.json")
    have=$(ls "$P/$DI"/*_seg.b2nd 2>/dev/null | wc -l)
    echo "$(basename "$P"): preprocessed cases $have / $want, $(du -sh "$P" | cut -f1)"
    if [ "$have" -eq "$want" ]; then touch "$P/PREPROCESS_DONE"; else ok=0; fi
done
[ "$ok" = 1 ] || { echo "PREPROCESSING INCOMPLETE"; exit 1; }
df -h "$HOPE_ROOT" | tail -1
echo "Job finished $(date), exit status 0"
