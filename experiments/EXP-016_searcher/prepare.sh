#!/bin/bash
# EXP-016, step 2: build and preprocess the two nnU-Net datasets of round 2 that differ ONLY in the memory map:
#   Dataset521 later scan + aligned earlier scan (2 channels); Dataset522 the same + the two marks of the memory map (4 channels).
#   1. make_datasets.py (release, lists, links; stops when a memory map is missing)
#   2. fingerprints + integrity check, ResEnc M plans, 522 gets 521's patch, batch, spacing and network (harmonise_plans.py)
#   3. preprocessing (3d_fullres), count check, PREPROCESS_DONE in both folders
# Submit from the repo folder (CPU, after the memory maps):
#   qsub -N hope_r2_prep [-hold_jid hope_mem_maps] experiments/EXP-016_searcher/prepare.sh
# Test: prepare.sh <nnunet base with ready raw folders>   (step 1 is skipped; FINGERPRINTS_READY=1 also skips the fingerprints)
#$ -S /bin/bash
#$ -N hope_r2_prep
#$ -pe smp 8
#$ -l tmem=6G
#$ -l h_rt=12:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH"
BASE="${1:-$HOPE_ROOT/processed/nnunet}"; NP="${NP:-8}"
export nnUNet_raw="$BASE/nnUNet_raw" nnUNet_preprocessed="$BASE/nnUNet_preprocessed"
export nnUNet_results="$HOPE_ROOT/checkpoints/nnunet_unused" nnUNet_compile=f OMP_NUM_THREADS=1
PL=nnUNetResEncUNetMPlans
echo "Job ${JOB_ID:-local} started $(date): datasets 521 (without map) + 522 (with map)"
if [ -z "$1" ]; then
    "$HOPE_PYTHON" -I -u experiments/EXP-016_searcher/make_datasets.py --project "$HOPE_ROOT" --workers "$NP" || { echo "BUILDING FAILED"; exit 1; }
fi
for ID in 521 522; do
    R=$(ls -d "$nnUNet_raw"/Dataset${ID}_* 2>/dev/null | head -1); P="$nnUNet_preprocessed/$(basename "$R")"
    [ -n "$R" ] && [ -f "$R/dataset.json" ] && [ -f "$P/splits_final.json" ] || { echo "STOP: Dataset$ID missing"; exit 1; }
    rm -f "${P:?}/PREPROCESS_DONE"
    cp "$R/dataset.json" "$P/dataset.json"
done
PA=$(ls -d "$nnUNet_preprocessed"/Dataset521_*); PB=$(ls -d "$nnUNet_preprocessed"/Dataset522_*)
[ -n "$FINGERPRINTS_READY" ] || nnUNetv2_extract_fingerprint -d 521 522 -np "$NP" --verify_dataset_integrity || { echo "FINGERPRINT FAILED"; exit 1; }
for ID in 521 522; do nnUNetv2_plan_experiment -d $ID -pl nnUNetPlannerResEncM || { echo "PLANNING $ID FAILED"; exit 1; }; done
python3 experiments/EXP-011_longitudinal-new-tumours/harmonise_plans.py "$PA/$PL.json" "$PB/$PL.json" || { echo "HARMONISING FAILED"; exit 1; }
nnUNetv2_preprocess -d 521 522 -plans_name "$PL" -c 3d_fullres -np "$NP" || { echo "PREPROCESSING FAILED"; exit 1; }
ok=1
for P in "$PA" "$PB"; do
    want=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['numTraining'])" "$nnUNet_raw/$(basename "$P")/dataset.json")
    DI=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['configurations']['3d_fullres']['data_identifier'])" "$P/$PL.json")
    have=$(ls "$P/$DI"/*_seg.b2nd 2>/dev/null | wc -l)
    echo "$(basename "$P"): preprocessed cases $have / $want, $(du -sh "$P" | cut -f1)"
    if [ "$have" -eq "$want" ]; then touch "$P/PREPROCESS_DONE"; else ok=0; fi
done
[ "$ok" = 1 ] || { echo "PREPROCESSING INCOMPLETE"; exit 1; }
echo "Job finished $(date), exit status 0"
