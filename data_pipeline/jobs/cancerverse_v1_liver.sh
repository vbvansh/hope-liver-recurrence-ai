#!/bin/bash
# CancerVerse v1 (HCC, 1,750 scans): TotalSegmentator liver mask on every CT scan (same call and settings as Steps 5
# and 8: steps/liver_masks.py, task total, liver only), as an array job over outputs/cancerverse/v1_hcc/liver_scan_list.csv
# (25 scans per task, 70 tasks; the list is written from v1_hcc/scans.csv on first use). The label archive has no liver
# organ mask, so the crop (liver box + 20 mm, decision B2) comes from these masks. Output:
# outputs/liver_masks/CancerVerse/<scan>/liver_ct.nii.gz; logs outputs/liver_masks/log/cv_v1_task_<k>.csv (counts only
# in the job log). Finished scans are skipped, so a task can be submitted again.
# Submit from the repo folder:  qsub -t 1-70 -tc 10 data_pipeline/jobs/cancerverse_v1_liver.sh
#$ -S /bin/bash
#$ -N hope_cv_liver
#$ -l gpu=true
#$ -l tmem=16G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log

source data_pipeline/jobs/project_env.sh
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} started $(date)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1
LIST="$HOPE_ROOT/outputs/cancerverse/v1_hcc/liver_scan_list.csv"
if [ ! -f "$LIST" ]; then
    "$HOPE_PYTHON" -I - "$HOPE_ROOT" "$LIST" <<'PY' || { echo "LIST FAILED"; exit 1; }
import csv, os, sys
root, out = sys.argv[1:]
rows = list(csv.DictReader(open(os.path.join(root, "outputs", "cancerverse", "v1_hcc", "scans.csv"))))
part = out + ".part%d" % os.getpid()
with open(part, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["scan_id", "dataset", "patient", "phase", "source", "member"])
    for r in rows:
        w.writerow(["CancerVerse_%s_ct" % r["cv_id"], "CancerVerse", r["cv_id"], "ct",
                    os.path.join(root, "data", "CancerVerse", "ct", r["cv_id"], "ct.nii.gz"), ""])
os.replace(part, out)
print("liver scan list: %d scans" % len(rows))
PY
fi
THREADS=3
export OMP_NUM_THREADS=$THREADS MKL_NUM_THREADS=$THREADS
export TOTALSEG_WEIGHTS_PATH="$HOPE_ROOT/cache/totalsegmentator/nnunet/results"
export TOTALSEG_HOME_DIR="${TMPDIR:-/tmp}/totalseg_home_${JOB_ID}_${SGE_TASK_ID:-0}"
mkdir -p "$TOTALSEG_HOME_DIR"
status=0
"$HOPE_ROOT/envs/totalseg/bin/python" -I -u data_pipeline/steps/liver_masks.py --data "$HOPE_ROOT/data" \
    --out "$HOPE_ROOT/outputs/liver_masks" --task "$SGE_TASK_ID" --threads $THREADS \
    --scan-list "$LIST" --log-prefix cv_v1_task || status=$?
rm -rf "${TOTALSEG_HOME_DIR:?}"
echo "Job finished $(date), exit status $status"
exit $status
