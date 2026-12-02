#!/bin/bash
# Pictures of one evaluated experiment (evaluation/pictures.py): for validation and test, every found lesion, every
# missed lesion and every false alarm at the experiment's lesion pass mark, true outline green, model's answer red,
# ignore regions yellow. Needs EVAL_DONE (experiments/nnunet_evaluate.sh); works after the probability files were
# removed (uses the candidate maps). Output: outputs/experiments/<EXP>/pictures/{val,test}/{found,missed,false_alarms}/
# + index.csv (case ids: keep on disk, never commit). Use validation pictures to decide changes; test pictures only to
# look at final behaviour. ~5-15 min.
# Usage (from the repo folder): qsub -N hope_pics_<exp> [-hold_jid hope_eval_<exp>] experiments/nnunet_pictures.sh <EXP_ID> [out_root]
#$ -S /bin/bash
#$ -N hope_nnunet_pics
#$ -l tmem=8G
#$ -l h_rt=2:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1
EXP="$1"; ROOT="${2:-$HOPE_ROOT}"
[ -n "$EXP" ] || { echo "usage: nnunet_pictures.sh <EXP_ID> [out_root]"; exit 1; }
O="$ROOT/outputs/experiments/$EXP"
echo "Job $JOB_ID started $(date): pictures for $EXP"
[ -f "$O/EVAL_DONE" ] || { echo "STOP: the experiment has not been evaluated (no EVAL_DONE)"; exit 1; }
for S in val test; do
    "$HOPE_PYTHON" -I -u evaluation/pictures.py --release "$HOPE_ROOT/processed/v1" --pred "$O/candidates_$S" \
        --score "$O/score_$S" --out "$O/pictures/$S" || { echo "PICTURES FAILED ($S)"; exit 1; }
done
echo "Job finished $(date), exit status 0"
