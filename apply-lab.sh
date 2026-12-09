#!/usr/bin/env bash
# 실습 폴더의 overlay/ 를 내 실습 저장소($MY_WORK)에 그대로 복사한다.
#
#   사용법 (Git Bash):
#     export MY_WORK=<내 실습 저장소 경로>
#     ./apply-lab.sh lab01_issue-to-draft-pr
#     ./apply-lab.sh lab02_claude-actions  
#     ./apply-lab.sh lab03_claude-code-automation  "$MY_WORK"   # 대상 경로를 직접 줘도 된다
#
#   - 이미 있는 파일은 덮어쓰기 전에 <파일>.bak 으로 백업한다.
#   - 복사만 한다. git add / commit 은 각 실습 README 의 순서대로 직접 한다.
set -euo pipefail

LAB="${1:?사용법: ./apply-lab.sh <lab 폴더> [대상 저장소]}"
TARGET="${2:-${MY_WORK:?MY_WORK 를 설정하거나 대상 저장소 경로를 두 번째 인자로 주세요}}"
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/${LAB%/}/overlay"

[ -d "$SRC" ] || { echo "overlay 폴더가 없습니다: $SRC" >&2; exit 1; }
[ -d "$TARGET/.git" ] || { echo "git 저장소가 아닙니다: $TARGET" >&2; exit 1; }
TARGET="$(cd "$TARGET" && pwd)"   # 상대 경로를 절대 경로로

cd "$SRC"
find . -type f | sed 's#^\./##' | while read -r f; do
  dest="$TARGET/$f"
  mkdir -p "$(dirname "$dest")"
  if [ -f "$dest" ] && ! cmp -s "$f" "$dest"; then
    cp "$dest" "$dest.bak"
    echo "백업  $f.bak"
  fi
  cp "$f" "$dest"
  echo "복사  $f"
done

# 셸 스크립트는 실행 권한을 준다 (Windows 에서는 무시됨)
find "$TARGET/scripts" -name '*.sh' -exec chmod +x {} + 2>/dev/null || true
echo "완료: $LAB → $TARGET"
