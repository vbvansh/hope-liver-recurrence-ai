#!/bin/bash
# EXP-016, step 4: the published methods, trained on our pairs with nnU-Net's data variation and schedule (trainers/nnUNetTrainer_Published.py).
#   qsub -N hope_pub_dw    experiments/EXP-016_searcher/published.sh DiffWeighting
#   qsub -N hope_pub_simu  experiments/EXP-016_searcher/published.sh SimUNet
#   qsub -N hope_pub_life  experiments/EXP-016_searcher/published.sh LiFENet
#   qsub -N hope_pub_find  experiments/EXP-016_searcher/published.sh Finder      (tumour finder for Auto-MBT; also predicts the last scans)
# Each: training (1,000 epochs), validation and test predictions like every nnU-Net run (experiments/nnunet_run.sh). Runs EXP-016-pub-<name>.
#$ -S /bin/bash
#$ -N hope_pub
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100
#$ -l tmem=48G
#$ -l h_rt=72:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
M="$1"; ID=521
case "$M" in DiffWeighting|SimUNet|Finder) ;; LiFENet) ID=522;; *) echo "unknown method: $M"; exit 1;; esac
export nnUNet_extTrainer="$PWD/experiments/EXP-016_searcher/trainers"
R="EXP-016-pub-$M"; PL=nnUNetResEncUNetMPlans
bash experiments/nnunet_run.sh "$R" $PL "nnUNetTrainer_$M" $ID || { echo "RUN FAILED"; exit 1; }
[ "$M" = Finder ] || exit 0
# the finder on the LAST scans of the validation and test pairs (already aligned onto the new scan): outlines only, no probability files
source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH" nnUNet_raw="$HOPE_ROOT/processed/nnunet/nnUNet_raw" nnUNet_preprocessed="$HOPE_ROOT/processed/nnunet/nnUNet_preprocessed"
export nnUNet_results="$HOPE_ROOT/checkpoints/$R/nnUNet_results" nnUNet_compile=f OMP_NUM_THREADS=1
I="$HOPE_ROOT/work/exp016_last_scans"; O="$HOPE_ROOT/outputs/experiments/$R/pred_last"; mkdir -p "$I" "$O"
"$HOPE_PYTHON" -I - "$HOPE_ROOT" "$I" <<'P' || { echo "INPUT LINKS FAILED"; exit 1; }
import os, sys
root, out = sys.argv[1:]
rel = os.path.join(root, "outputs", "experiments", "round2", "release", "lists")
n = 0
for s in ("val", "test"):
    for p in (x.strip() for x in open(os.path.join(rel, s + ".txt"))):
        src = os.path.join(root, "outputs", "experiments", "EXP-011a", "aligned", p, "prior_on_current.nii.gz")
        for c in (0, 1):
            d = os.path.join(out, "%s_%04d.nii.gz" % (p, c))
            if not os.path.lexists(d):
                os.symlink(src, d)
        n += 1
print("last scans:", n)
P
nnUNetv2_predict -i "$I" -o "$O" -d 521 -c 3d_fullres -p $PL -tr nnUNetTrainer_Finder -f 0 -chk checkpoint_final.pth --continue_prediction -npp 3 -nps 3 || { echo "PREDICTION OF THE LAST SCANS FAILED"; exit 1; }
[ "$(ls "$O"/*.nii.gz | wc -l)" -eq "$(ls "$I"/*_0000.nii.gz | wc -l)" ] && touch "$O/PREDICT_DONE" || { echo "INCOMPLETE"; exit 1; }
echo "Job finished $(date), exit status 0"
