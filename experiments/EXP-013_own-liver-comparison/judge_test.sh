#!/bin/bash
# EXP-013 test check, step 2: the finished judges (without own liver) score the test spots and nnU-Net's test marks
# (judge_test.py). No training, no tumour map opened. One GPU, ~1 h. Needs make_spots.sh A_test and B_test.
# Output: outputs/experiments/EXP-013/test/judge/{A,B,B_extra}/ (a finished part is skipped).
#   qsub -hold_jid hope_e13_tspots experiments/EXP-013_own-liver-comparison/judge_test.sh
#$ -S /bin/bash
#$ -N hope_e13_tjudge
#$ -l gpu=true
#$ -l gpu_type=a6000|a40|l40s|rtx6000ada|rtx8000|a100|a100_80|h100|a10|l4|rtx3090
#$ -l tmem=24G
#$ -l h_rt=6:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log
source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=2
HERE=experiments/EXP-013_own-liver-comparison; E="$HOPE_ROOT/outputs/experiments"; C="$HOPE_ROOT/checkpoints/EXP-013"; K="$HOPE_ROOT/work/exp013"
O="$E/EXP-013/test/judge"; V="$E/EXP-011b/eval/views/candidates/EXP-011b-B"
echo "Job $JOB_ID started $(date)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
part() {   # <folder> <arguments of judge_test.py>
    [ -f "$O/$1/DONE" ] && { echo "$1: already done"; return 0; }
    "$HOPE_ROOT/envs/totalseg/bin/python" -I -u $HERE/judge_test.py --out "$O/$1" "${@:2}" || { echo "JUDGE FAILED ($1)"; exit 1; }
}
part A --data A --spots "$K/A_test" --models "$C"/A_noown_f{1,2,3,4,5} --partners "EXP-007b=$E/EXP-007b/candidates_test" "EXP-007a=$E/EXP-007a/candidates_test"
part B --data B --spots "$K/B_test" --models "$C/B_noown" --cases "$E/EXP-011b/pair_release/lists/test.txt" --partners "EXP-011b-B=$V/new_test"
part B_extra --data B --spots "$K/B_test" --models "$C/B_noown" --cases "$E/EXP-011b/extra_release/lists/all.txt" --partners "EXP-011b-B=$V/new_extra"
echo "TEST SPOTS JUDGED"
echo "Job finished $(date), exit status 0"
