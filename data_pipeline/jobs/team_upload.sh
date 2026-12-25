#!/bin/bash
# Upload the team's data folder (release/team_repository.py: six datasets under their original names) to Google Drive
# (OneDrive offers only 100 GB; Vansh, 24 Dec 2026) with rclone, one dataset per job, then compare every file with the copy there. Sends exactly the files named in
# the dataset's checksums.md5 (+ the list itself); cases/ holds links to the checked releases, rclone sends the real files.
# The comparison uses the MD5 that Google Drive keeps for each file; teammates use checksums.md5.
#   qsub data_pipeline/jobs/team_upload.sh <dataset> [--test]
#   dataset: MCT-LTDiag | PLC-CECT | WAW-TACE | TCIA-Colorectal-Liver-Metastases | LiTS | CancerVerse | README (the top one)
#   --test : tables, README and 2 cases only, into <destination>_test
# Destination: HOPE_TEAM_DEST (default "gdrive:HOPE_Liver_CT_Data", the connection used for the earlier releases: Vansh,
# 24 Dec 2026; it uses rclone's shared Google client id, which stops during 2026). A local folder works for script tests. Rerun after a failure: finished files are skipped. Different datasets may upload at the same time (2 at most).
#$ -S /bin/bash
#$ -N hope_team_upload
#$ -l tmem=2G
#$ -l h_rt=96:00:00
#$ -cwd
#$ -j y
#$ -o logs/$JOB_NAME.$JOB_ID.log

set -uo pipefail
source data_pipeline/jobs/project_env.sh
RCLONE="${RCLONE:-$HOPE_ROOT/envs/tools/bin/rclone}"
DS="${1:?usage: team_upload.sh <dataset> [--test]}"
SRC="$HOPE_ROOT/processed/team_repository"; ROOT="${HOPE_TEAM_DEST:-gdrive:HOPE_Liver_CT_Data}"; MODE=full
[ "${2:-}" = --test ] && { MODE=test; ROOT="${ROOT}_test"; }
echo "Job ${JOB_ID:-local} started $(date): $DS ($MODE)"
if [ "$DS" = README ]; then
    "$RCLONE" copyto "$SRC/README.md" "$ROOT/README.md"; status=$?
    echo "Job finished $(date), exit status $status"; exit $status
fi
SRC="$SRC/$DS"; DEST="$ROOT/$DS"
[ -f "$SRC/checksums.md5" ] || { echo "STOP: $DS is not built yet (no checksums.md5; release/team_repository.py)"; exit 1; }
WORK=$(mktemp -d "${TMPDIR:-/tmp}/hope_team.XXXXXX"); trap 'rm -rf "${WORK:?}"' EXIT
if [ "$MODE" = test ]; then
    grep -v '  cases/' "$SRC/checksums.md5" > "$WORK/sums"
    for c in $(grep -o '  cases/[^/]*/' "$SRC/checksums.md5" | uniq | head -2 | tr -d ' '); do grep -F "  $c" "$SRC/checksums.md5" >> "$WORK/sums"; done
else
    cp "$SRC/checksums.md5" "$WORK/sums"
fi
cut -c35- "$WORK/sums" > "$WORK/files.txt"; echo "checksums.md5" >> "$WORK/files.txt"
echo "files to send: $(wc -l < "$WORK/files.txt")"
OPT=(--copy-links --files-from "$WORK/files.txt" --retries 5 --low-level-retries 20 --stats 10m --stats-one-line --stats-log-level NOTICE)
VER=(--drive-chunk-size 64M --tpslimit 8)   # Google allows about 10 requests a second per client id
status=0
echo "1/2 upload";  "$RCLONE" copy "$SRC" "$DEST" "${OPT[@]}" ${VER[@]+"${VER[@]}"} --transfers 8 --checkers 8 || status=1
echo "2/2 compare"; "$RCLONE" check "$SRC" "$DEST" "${OPT[@]}" --one-way --checkers 8 || status=1
echo "Job finished $(date), exit status $status"
exit $status
