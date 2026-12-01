#!/bin/bash
# Plan the nnU-Net configurations of EXP-002 / EXP-003 without new preprocessing: the default U-Net planner
# (plans "nnUNetPlans") and the residual-encoder L planner ("nnUNetResEncUNetLPlans"). Both name their 3d_fullres
# data folder "nnUNetPlans_3d_fullres" (nnU-Net's residual-encoder planners reuse the default preprocessing), the
# folder data_pipeline/jobs/nnunet_preprocess.sh already filled for EXP-001's ResEnc M plans. Checks that every new
# plan uses that folder with the same spacing and normalisation as the M plans and that the folder is complete,
# prints each plan's patch and batch size, and writes PLANS_DONE in the preprocessed dataset folder.
# Real dataset (501) only after the runner smoke test passed (work/nnunet_smoke/RUNNER_SMOKE_DONE). ~5-15 min.
# Usage (from the repo folder): qsub [-hold_jid hope_runner_smoke] experiments/nnunet_plan.sh [dataset_id] [nnunet_base]
#$ -S /bin/bash
#$ -N hope_nnunet_plan
#$ -l tmem=8G
#$ -l h_rt=2:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH"
ID="${1:-501}"
BASE="${2:-$HOPE_ROOT/processed/nnunet}"
export nnUNet_raw="$BASE/nnUNet_raw" nnUNet_preprocessed="$BASE/nnUNet_preprocessed" nnUNet_results="$BASE/unused_results"
export nnUNet_compile=f OMP_NUM_THREADS=1
echo "Job $JOB_ID started $(date): planning dataset $ID"
if [ "$ID" = 501 ]; then
    [ -f "$HOPE_ROOT/work/nnunet_smoke/RUNNER_SMOKE_DONE" ] || { echo "STOP: the runner smoke test has not passed"; exit 1; }
fi
D=$(ls -d "$nnUNet_raw"/Dataset$(printf %03d "$ID")_* | head -1)
P="$nnUNet_preprocessed/$(basename "$D")"
rm -f "${P:?}/PLANS_DONE"
for PL in ExperimentPlanner nnUNetPlannerResEncL; do
    nnUNetv2_plan_experiment -d "$ID" -pl "$PL" || { echo "PLANNING FAILED ($PL)"; exit 1; }
done
"$HOPE_PYTHON" -I - "$P" "$D/dataset.json" <<'EOF' || { echo "PLAN CHECK FAILED"; exit 1; }
import glob, json, os, sys
P, dsj = sys.argv[1], sys.argv[2]
ref_plans = json.load(open(os.path.join(P, "nnUNetResEncUNetMPlans.json")))
ref = ref_plans["configurations"]["3d_fullres"]
n_train = json.load(open(dsj))["numTraining"]
for name in ("nnUNetPlans", "nnUNetResEncUNetLPlans"):
    pl = json.load(open(os.path.join(P, name + ".json")))
    c = pl["configurations"]["3d_fullres"]
    for k in ("data_identifier", "spacing", "normalization_schemes", "use_mask_for_norm", "resampling_fn_data"):
        assert c[k] == ref[k], (name, k, c[k], ref[k])
    assert pl["foreground_intensity_properties_per_channel"] == ref_plans["foreground_intensity_properties_per_channel"], name
    n = len(glob.glob(os.path.join(P, c["data_identifier"], "*_seg.b2nd")))
    assert n == n_train, (name, "preprocessed cases", n, n_train)
    a = c["architecture"]
    print("%s: data %s (%d / %d cases), spacing %s, patch %s, batch %d, network %s, stages %d, features %s" % (
        name, c["data_identifier"], n, n_train, c["spacing"], c["patch_size"], c["batch_size"],
        a["network_class_name"].split(".")[-1], a["arch_kwargs"]["n_stages"], a["arch_kwargs"]["features_per_stage"]))
print("plans reuse the existing preprocessed data: OK")
EOF
touch "$P/PLANS_DONE"
echo "Job finished $(date), exit status 0"
