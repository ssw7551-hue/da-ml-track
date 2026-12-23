#!/bin/bash
# 배포 뒤 정리: bash code/release.sh <버전> "<커밋 제목>"  → sha 기록, README 버전, 커밋, push
set -e; cd "$(dirname "$0")/.."
prev=$(($1-1))   # 라이브 파일 목록은 직전 기록을 따름(새 파일을 올리면 그 기록에 먼저 추가)
awk '{print $2}' "docs/live_sha_v$prev.txt" > /tmp/_live.lst
(cd site && xargs sha256sum < /tmp/_live.lst) > "docs/live_sha_v$1.txt"
sed -i -E "s/현재 Version [0-9]+/현재 Version $1/" README.md
git add -A; git commit -q -m "$2" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01NLPoZfM1QWyuQ1fwTG6M7J"
git push -q -u origin main; git status -sb | head -2
