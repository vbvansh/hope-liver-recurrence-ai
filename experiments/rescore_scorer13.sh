#!/bin/bash
# Scorer 1.3 (counting rule of 14 Dec 2026: lesion-level targets = cancers only (class 1), haemangiomas neutral,
# patient level unchanged): re-score EVERY experiment from its saved candidates (no GPU, no new predictions), with the
# pass marks chosen again on validation / cross-validation by the same rules. Earlier (scorer 1.2) results are moved,
# never deleted: outputs/experiments/<run>/scorer1.2/, the cards' results/scorer1.2/, comparisons' scorer1.2/.
# Every step leaves a marker and is skipped when the job is submitted again.
#   wave 1  EXP-001, EXP-002, EXP-003, EXP-005 (validation -> pass marks -> validation + test, pictures)
#   wave 2  EXP-006, EXP-008b (our validation / test), EXP-007a, EXP-007b (pooled cross-validation -> test)
#   wave 3  EXP-008a / EXP-008b on the CancerVerse test (pass marks of EXP-005 / EXP-008b, re-chosen in waves 1-2);
#           EXP-004 (paired comparison + error study, its run.sh) and EXP-009 (weight, pass marks, scores,
#           comparison: its run.sh) run again after their old outputs are moved aside
#   wave 4  the other paired comparisons (2000 bootstrap resamples + McNemar)
# Logs per step: logs/rescore13/<step>.log (counts only). ~3-6 h, 4 cores.
# Submit from the repo folder:  qsub experiments/rescore_scorer13.sh
#$ -S /bin/bash
#$ -N hope_rescore13
#$ -pe smp 4
#$ -l tmem=2G
#$ -l h_rt=16:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

source data_pipeline/jobs/project_env.sh
export OMP_NUM_THREADS=1 MPLBACKEND=Agg
X="$HOPE_ROOT/outputs/experiments"
L=logs/rescore13
mkdir -p "$L"
echo "Job $JOB_ID started $(date)"
grep -q '^SCORER_VERSION = "1.3' evaluation/scorer.py || { echo "STOP: evaluation/scorer.py is not version 1.3"; exit 1; }
RS() { "$HOPE_PYTHON" -I -u evaluation/rescore.py "$@"; }
pids=(); names=()
bg() { local name="$1"; shift; ( "$@" ) > "$L/$name.log" 2>&1 & pids+=($!); names+=("$name"); }
wave() {   # wait for the steps started with bg; stop the job if one failed
    local i bad=0
    for i in "${!pids[@]}"; do
        if wait "${pids[$i]}"; then echo "  ok: ${names[$i]} ($(tail -1 "$L/${names[$i]}.log"))"
        else echo "  FAILED: ${names[$i]} (see $L/${names[$i]}.log)"; bad=1; fi
    done
    pids=(); names=()
    [ "$bad" -eq 0 ] || { echo "Job finished $(date), exit status 1"; exit 1; }
}

echo "== wave 1 $(date +%H:%M)"
bg EXP-001 RS run --root "$HOPE_ROOT" --run EXP-001 --kind standard --card experiments/EXP-001_nnunet-resenc-m-baseline
bg EXP-002 RS run --root "$HOPE_ROOT" --run EXP-002 --kind standard --card experiments/EXP-002_nnunet-resenc-l
bg EXP-003 RS run --root "$HOPE_ROOT" --run EXP-003 --kind standard --card experiments/EXP-003_nnunet-default-unet
bg EXP-005 RS run --root "$HOPE_ROOT" --run EXP-005 --kind standard --card experiments/EXP-005_resenc-m-pvp-only
wave
echo "== wave 2 $(date +%H:%M)"
bg EXP-006 RS run --root "$HOPE_ROOT" --run EXP-006 --kind standard --card experiments/EXP-006_resenc-m-small-lesion-sampling
bg EXP-008b RS run --root "$HOPE_ROOT" --run EXP-008b --kind standard --card experiments/EXP-008_cancerverse-v1-hcc \
    --prefix EXP-008b_
bg EXP-007a RS run --root "$HOPE_ROOT" --run EXP-007a --kind cv --card experiments/EXP-007_five-fold-cv --prefix EXP-007a_
bg EXP-007b RS run --root "$HOPE_ROOT" --run EXP-007b --kind cv --card experiments/EXP-007_five-fold-cv --prefix EXP-007b_
wave

echo "== wave 3 $(date +%H:%M)"
bg EXP-008a_cancerverse RS run --root "$HOPE_ROOT" --run EXP-008a --kind cancerverse --pass-marks-from EXP-005 \
    --card experiments/EXP-008_cancerverse-v1-hcc --prefix EXP-008a_
bg EXP-008b_cancerverse RS run --root "$HOPE_ROOT" --run EXP-008b --kind cancerverse --pass-marks-from EXP-008b \
    --card experiments/EXP-008_cancerverse-v1-hcc --prefix EXP-008b_
exp004() {
    local M="$X/EXP-004/RESCORE_scorer1.2_DONE" C=experiments/EXP-004_paired-comparison-error-study
    [ -f "$M" ] && { echo "EXP-004: already redone, skipped"; return 0; }
    RS archive --paths "$X/EXP-004" --items compare error_study || return 1
    RS archive --paths "$C/results" --items compare.csv mcnemar.csv paired_comparison.md error_study.md || return 1
    bash "$C/run.sh" || return 1
    touch "$M"; echo "EXP-004: redone"
}
exp009() {
    local M="$X/EXP-009a/RESCORE_scorer1.2_DONE" C=experiments/EXP-009_phase-roles-fusion
    local CMP=EXP-001_EXP-005_EXP-009a_EXP-009b
    [ -f "$M" ] && { echo "EXP-009: already redone, skipped"; return 0; }
    RS archive --paths "$X/EXP-009a" "$X/EXP-009b" --items sweep candidates_val candidates_test choose_on_val \
        score_val score_test pictures pass_marks.json EVAL_DONE || return 1
    RS archive --paths "$C/results" --items $(cd "$C/results" && ls -d EXP-009a_* EXP-009b_* 2>/dev/null) || return 1
    RS archive --paths "$X/compare/$CMP" --items $(cd "$X/compare/$CMP" && ls | grep -v "^scorer1.2$") || return 1
    RS archive --paths "experiments/comparisons/$CMP" --items summary.md compare.csv mcnemar.csv || return 1
    bash "$C/run.sh" || return 1
    touch "$M"; echo "EXP-009: redone"
}
bg EXP-004 exp004
bg EXP-009 exp009
wave

echo "== wave 4 $(date +%H:%M)"
cmp_() { local name="$1"; shift; RS compare --root "$HOPE_ROOT" --out "$X/compare/$name" --copy-to "experiments/comparisons/$name" "$@"; }
bg cmp_001_005_006 cmp_ EXP-001_EXP-005_EXP-006 --exps EXP-001 EXP-005 EXP-006 --splits val test
bg cmp_001_007a cmp_ EXP-001_EXP-007a_test --exps EXP-001 EXP-007a --splits test
bg cmp_007a_007b cmp_ EXP-007a_EXP-007b --exps EXP-007a EXP-007b --splits cv test
bg cmp_005_008b cmp_ EXP-005_EXP-008b --exps EXP-005 EXP-008b --splits val test
wave
bg cmp_008a_008b cmp_ EXP-008a_EXP-008b --exps EXP-008a EXP-008b --splits cvtest --release "$HOPE_ROOT/processed/cancerverse_v1"
wave
echo "markers: runs $(ls "$X"/*/RESCORE_scorer1.2_*DONE 2>/dev/null | wc -l) / 12 (8 runs + 2 CancerVerse + EXP-004 + EXP-009), comparisons $(ls "$X"/compare/*/RESCORE_scorer1.2_DONE 2>/dev/null | wc -l) / 5 (+ EXP-009's own)"
echo "Job finished $(date), exit status 0"
