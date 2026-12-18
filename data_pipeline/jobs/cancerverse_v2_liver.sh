#!/bin/bash
# CancerVerse v2 (all other liver-outline patients), one download batch: TotalSegmentator liver mask on every CT scan of
# the batch (same call and settings as v1: steps/liver_masks.py, task total, liver only), as an array job over
# outputs/cancerverse/v2_general/liver_scan_list_batch<B>.csv (25 scans per task; written from v2_general/scans.csv and
# subsets/v2_batch_<B>.csv on first use). The crop (liver box + 20 mm) comes from these masks. Output:
# outputs/liver_masks/CancerVerse/<scan>/liver_ct.nii.gz (same folder as v1: scan ids are unique); logs
# outputs/liver_masks/log/cv_v2_b<B>_task_<k>.csv (counts only in the job log). Finished scans are skipped, so a task can
# be submitted again.
# Submit from the repo folder (batch 1: 1,411 scans = 57 tasks):
#   qsub -t 1-57 -tc 15 data_pipeline/jobs/cancerverse_v2_liver.sh 1
#$ -S /bin/bash
#$ -N hope_cv2_liver
#$ -l gpu=true
#$ -l tmem=16G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.$TASK_ID.log

source data_pipeline/jobs/project_env.sh
BATCH="${1:?usage: cancerverse_v2_liver.sh <batch>}"
echo "Job $JOB_ID task ${SGE_TASK_ID:-none} batch $BATCH started $(date)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1
LIST="$HOPE_ROOT/outputs/cancerverse/v2_general/liver_scan_list_batch${BATCH}.csv"
# tasks starting together raced on writing the list (batch 2, 15 Dec: 2 tasks failed): tasks > 1 wait a little,
# every task re-checks, and an existing list written by another task is accepted
[ "${SGE_TASK_ID:-1}" -gt 1 ] && sleep $(( (SGE_TASK_ID % 20) + 5 ))
if [ ! -f "$LIST" ]; then
    "$HOPE_PYTHON" -I - "$HOPE_ROOT" "$BATCH" "$LIST" <<'PY' || { echo "LIST FAILED"; exit 1; }
import csv, os, sys
root, batch, out = sys.argv[1:]
cv = os.path.join(root, "outputs", "cancerverse")
keep = set(r["cv_id"] for r in csv.DictReader(open(os.path.join(cv, "subsets", "v2_batch_%s.csv" % batch))))
rows = [r for r in csv.DictReader(open(os.path.join(cv, "v2_general", "scans.csv"))) if r["cv_id"] in keep]
if len(rows) != len(keep):
    sys.exit("batch list and scan list disagree")
part = out + ".part%d.%s" % (os.getpid(), os.environ.get("SGE_TASK_ID", "0"))
with open(part, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["scan_id", "dataset", "patient", "phase", "source", "member"])
    for r in rows:
        w.writerow(["CancerVerse_%s_ct" % r["cv_id"], "CancerVerse", r["cv_id"], "ct",
                    os.path.join(root, "data", "CancerVerse", "ct", r["cv_id"], "ct.nii.gz"), ""])
import time
for attempt in range(5):
    try:
        os.replace(part, out)
        break
    except FileNotFoundError:
        if os.path.exists(out):
            break
        time.sleep(3)
else:
    sys.exit("could not write the list")
if os.path.exists(part):
    os.remove(part)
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
    --scan-list "$LIST" --log-prefix "cv_v2_b${BATCH}_task" || status=$?
rm -rf "${TOTALSEG_HOME_DIR:?}"
echo "Job finished $(date), exit status $status"
exit $status
