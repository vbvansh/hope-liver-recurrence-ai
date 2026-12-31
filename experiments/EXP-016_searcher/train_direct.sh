#!/bin/bash
# Training of one nnU-Net network (also the published methods) and its marks for evaluate.sh, WITHOUT probability files on disk.
#   bash experiments/EXP-016_searcher/train_direct.sh <run> <plans> <trainer> <dataset id>     (called by published.sh inside a GPU job)
#   qsub -N hope_direct_test <GPU options> experiments/EXP-016_searcher/train_direct.sh test   compares the marks of 5 validation pairs with
#        those made from the probability files of EXP-016-nnunet-map: they must be the same
# Resumable: goes on from the last checkpoint (saved every 50 epochs); predicted pairs are skipped.
#$ -S /bin/bash
#$ -N hope_direct
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100
#$ -l tmem=48G
#$ -l h_rt=2:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export PATH="$HOPE_ROOT/envs/totalseg/bin:$PATH"
B="$HOPE_ROOT/processed/nnunet"; E="$HOPE_ROOT/outputs/experiments"; L="$E/round2/release/lists"
export nnUNet_raw="$B/nnUNet_raw" nnUNet_preprocessed="$B/nnUNet_preprocessed" nnUNet_compile=f nnUNet_n_proc_DA=8 OMP_NUM_THREADS=1
if [ "$1" = test ]; then
    R=EXP-016-nnunet-map; T="$HOPE_ROOT/work/exp016_direct_test/${JOB_ID:-local}"; mkdir -p "$T/lists" "$T/npz"
    export nnUNet_results="$HOPE_ROOT/checkpoints/$R/nnUNet_results"
    M=$(ls -d "$nnUNet_results"/Dataset522_*/*__3d_fullres); D=$(ls -d "$nnUNet_raw"/Dataset522_*)
    ls "$M/fold_0/validation" | grep npz | head -5 | sed 's/.npz//' > "$T/lists/val.txt"
    while read -r p; do ln -sf "$M/fold_0/validation/$p.npz" "$T/npz/$p.npz"; done < "$T/lists/val.txt"
    python3 -u experiments/EXP-016_searcher/predict_direct.py --model "$M" --raw "$D" --lists "$T/lists" --splits val --out "$T/direct" || { echo "TEST FAILED"; exit 1; }
    "$HOPE_PYTHON" -I evaluation/candidates_from_nnunet.py --npz-dir "$T/npz" --release "$E/round2/release" --out "$T/files" --classes 1 --patient-classes 1 || { echo "TEST FAILED"; exit 1; }
    "$HOPE_PYTHON" -I - "$T" <<'P' || { echo "TEST FAILED"; exit 1; }
import csv, sys
T = sys.argv[1]
rd = lambda f: {(r["case_id"], r.get("candidate_id", "")): float(r["score"]) for r in csv.DictReader(open(f))}
import collections
for f in ("scores.csv", "patient_scores.csv"):
    a, b = rd(T + "/direct/cand_val/" + f), rd(T + "/files/" + f)
    n = lambda d: collections.Counter(k[0] for k in d)
    big = lambda d: sorted(round(v, 2) for v in d.values() if v >= 0.05)
    print(f, "rows", len(a), len(b), "| largest score per pair differs by at most", max(abs(max(v for k, v in a.items() if k[0] == c) - max(v for k, v in b.items() if k[0] == c)) for c in n(b)),
          "| marks with a score of 0.05 or more:", len(big(a)), len(big(b)))
    assert set(n(a)) == set(n(b))
    assert all(abs(max(v for k, v in a.items() if k[0] == c) - max(v for k, v in b.items() if k[0] == c)) < 0.02 for c in n(b))
P
    echo "TEST PASSED"; echo "Job finished $(date), exit status 0"; exit 0
fi
R="$1"; PL="$2"; TR="$3"; ID="$4"
[ -n "$ID" ] || { echo "usage: train_direct.sh <run> <plans> <trainer> <dataset id>"; exit 1; }
export nnUNet_results="$HOPE_ROOT/checkpoints/$R/nnUNet_results"
echo "$R: $TR on dataset $ID, started $(date)"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1
D=$(ls -d "$nnUNet_raw/Dataset${ID}"_*); N=$(basename "$D"); O="$nnUNet_results/$N/${TR}__${PL}__3d_fullres/fold_0"
[ -f "$nnUNet_preprocessed/$N/PREPROCESS_DONE" ] || { echo "STOP: dataset $ID is not prepared"; exit 1; }
if [ ! -f "$O/TRAIN_DONE" ]; then
    A=("$ID" 3d_fullres 0 -p "$PL" -tr "$TR")
    if [ -f "$O/checkpoint_final.pth" ]; then :; elif [ -f "$O/checkpoint_latest.pth" ]; then nnUNetv2_train "${A[@]}" --c || exit 1; else nnUNetv2_train "${A[@]}" || exit 1; fi
    [ -f "$O/checkpoint_final.pth" ] || { echo "TRAINING INCOMPLETE"; exit 1; }
    touch "$O/TRAIN_DONE"
fi
python3 -u experiments/EXP-016_searcher/predict_direct.py --model "$(dirname "$O")" --raw "$D" --lists "$L" --splits val test --out "$E/$R" || { echo "PREDICTION FAILED"; exit 1; }
echo "$R: marks ready $(date)"
