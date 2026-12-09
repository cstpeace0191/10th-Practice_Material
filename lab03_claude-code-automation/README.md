# 실습 3. Lab 3–4 — 같은 이슈를 여러 에이전트로

> 강의노트 SECTION 04 — Lab 3 (OpenAI Codex · AGENTS.md · @codex review) · Lab 4 (Copilot · Antigravity · Jules · OpenHands 비교)
> 평가: 에이전트 비교 (Lab 3–4) 15점 — 같은 이슈를 2종 이상 에이전트로 수행한 PR 비교
> Lab 2 까지 마친 저장소(`$MY_WORK`)에서 이어서 한다.

## 학습 목표
- 모든 에이전트가 읽는 **AGENTS.md 단일 원본**을 만들고, CLAUDE.md 는 그것을 import 한다
- **Codex** CLI 를 설치해 보고, `@codex review` 로 PR 리뷰를 받는다 (P0 · P1)
- **Copilot** 코딩 에이전트에게 이슈를 할당한다 (`copilot-setup-steps.yml` · `copilot-instructions.md`)
- **Antigravity** 등 IDE 에이전트로 만든 커밋에 **트레일러**를 붙인다
- **같은 이슈**를 2종 이상의 에이전트로 처리한 PR 을 비교한다
- (참고) Jules · OpenHands 의 호출 방식과 차이를 비교표로 정리한다

## 폴더 구성
| 경로 | 내용 |
|------|------|
| `overlay/AGENTS.md` | 공통 규칙 단일 원본 + Codex 가 읽는 `## Review guidelines` |
| `overlay/CLAUDE.md` | `@AGENTS.md` 한 줄 (규칙을 복사하지 않고 import) |
| `overlay/.github/CODEOWNERS` | 에이전트 PR 에도 사람 리뷰어 강제 |
| `overlay/.github/workflows/claude.yml` | **Lab 2** 에서 사용: `@claude` 멘션 → Claude Code 실행 |
| `overlay/.github/workflows/claude-review.yml` | **Lab 2** 에서 사용: PR 자동 리뷰 (인라인 코멘트) |
| `overlay/.github/workflows/claude-implement.yml` | **Lab 2** 에서 사용: `agent-ready` 라벨 → Actions 에서 `/fix-issue` 실행 (3절 참고) |
| `overlay/.github/workflows/claude-daily.yml` | **Lab 2** 에서 사용: 평일 09:00 KST 일일 리포트 이슈 |
| `templates/compare.md` | 같은 이슈 PR 비교표 (과제 3 에 사용) |
| 이슈 본문 | `../lab01_issue-to-draft-pr/issues/issue-bulk-complete.md` (일괄 완료 API) 를 같이 쓴다 |

## 1. AGENTS.md 단일 원본
```bash
cd ..                                       # 10th-Practice_Material 폴더
./apply-lab.sh lab03_claude-code-automation # 기존 CLAUDE.md 는 CLAUDE.md.bak 으로 백업됨
# (Lab 2 의 워크플로 4개도 함께 복사된다 — Lab 2 에서 이미 설치했다면 그대로 덮어쓴다)
cd "$MY_WORK"
sed -i "s/@<GitHub ID>/@$ME/g" .github/CODEOWNERS
cat CLAUDE.md                               # → @AGENTS.md
```
Lab 1 의 `CLAUDE.md.bak` 에만 있던 규칙이 있으면 **AGENTS.md 로 옮기고** `.bak` 은 지운다.
슬라이드처럼 직접 만들어도 된다.
```bash
cat > CLAUDE.md <<'EOF'
@AGENTS.md
EOF
```
```bash
rm -f CLAUDE.md.bak
git add AGENTS.md CLAUDE.md .github/CODEOWNERS
git commit -m "docs: AGENTS.md as single source of agent rules"
git push
claude
> /memory          # CLAUDE.md 를 통해 AGENTS.md 가 로드되는지 확인
```

### Codex CLI (선택) — 로컬 실행
```bash
npm install -g @openai/codex
codex --version && codex login            # ChatGPT 계정 또는 API 키
cd "$MY_WORK" && codex                    # 대화형 TUI: /init → AGENTS.md 초안, /review → 변경사항 리뷰
codex exec "backend/spec 테스트를 실행하고 실패 원인을 요약해"   # 비대화형 (Claude 의 -p 와 같은 헤드리스)
```
세부 플래그는 버전에 따라 `codex --help` 로 확인한다. CLI 는 로컬 샌드박스에서 실행되고, 클라우드 작업은 `codex/` 브랜치로 PR 을 만든다.

## 2. 비교용 이슈 만들기
```bash
gh label create agent:claude  --color 7057ff 2>/dev/null || true
gh label create agent:codex   --color 1d76db 2>/dev/null || true
gh label create agent:copilot --color 0e8a16 2>/dev/null || true
gh label create agent:antigravity --color fbca04 2>/dev/null || true
gh issue create --title "POST /api/items/bulk-complete 일괄 완료" \
  --body-file ../lab01_issue-to-draft-pr/issues/issue-bulk-complete.md
```
아래에서는 이 이슈를 **#33** 으로 가정한다. **같은 이슈를 각 에이전트에게 맡긴다.**

## 3. Claude Code
```bash
claude -w feat-33-claude
> /fix-issue 33
```
(또는 `gh issue edit 33 --add-label agent-ready` 로 Actions 에서 실행)

### Actions 로 실행하기 (`claude-implement.yml`)
`overlay/.github/workflows/claude-implement.yml` 은 Lab 1 의 `/fix-issue` 를 그대로 재사용한다 (Lab 2 에서 이미 설치했다면 이 절은 복습).
- **선행 조건**: Lab 1 의 `.claude/commands/fix-issue.md` 가 저장소에 커밋되어 있어야 한다
- **Secret**: 저장소 Settings → Secrets 에 `ANTHROPIC_API_KEY` 등록
- **설정**: Settings → Actions → General → *Allow GitHub Actions to create and approve pull requests* 체크
- **중복 주의**: Lab 2 의 `claude-agent-ready.yml` 도 같은 `agent-ready` 라벨에 반응한다.
  둘을 함께 두면 같은 이슈를 두 번 처리하므로, 하나를 지우거나 `.disabled` 로 바꾼다
- **승인 단계**: `/fix-issue` 2단계(승인 대기)는 CI 에 사람이 없으므로 시스템 프롬프트로 건너뛰게 했다
- **프롬프트**: 이슈 번호만 전달한다 (제목 · 본문을 넣으면 프롬프트 인젝션 경로가 된다)
- **권한**: `--allowedTools` 로 git · `gh issue` · `gh pr create` · pytest · ruff 만 허용하고,
  force push 와 `gh pr merge` 는 `--disallowedTools` 로 막는다. 머지는 사람이 한다
- **CI 미실행**: `GITHUB_TOKEN` 으로 만든 PR 은 다른 워크플로(`ci.yml`)를 자동 실행하지 않는다.
  PR 에서 CI 가 안 돌면 빈 커밋을 push 하거나 PAT · GitHub App 토큰을 쓴다

## 4. Copilot 코딩 에이전트 — 이슈 할당 (Lab 4)
> 저장소에 Copilot coding agent 가 켜져 있어야 한다 (Copilot Pro+/Business/Enterprise, 저장소 설정).
먼저 Copilot 이 쓸 환경을 준비한다. job 이름은 `copilot-setup-steps` 로 고정이다.
```yaml
# .github/workflows/copilot-setup-steps.yml
name: "Copilot Setup Steps"
on:
  workflow_dispatch:
  push:
    paths: [.github/workflows/copilot-setup-steps.yml]
jobs:
  copilot-setup-steps:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6
      - run: |
          cd backend && uv venv
          uv pip install -r requirements.txt
```
`.github/copilot-instructions.md` 에는 테스트 명령(`cd backend && uv run --no-sync pytest`), 모든 엔드포인트에 정상·오류 테스트, `.github/workflows` 수정 금지를 적는다 (AGENTS.md 도 함께 읽는다).
```bash
gh issue edit 33 --add-assignee "@copilot"
gh pr list --author "app/copilot-swe-agent"      # copilot/ 브랜치의 PR
gh pr view <번호> --comments                     # 추가 지시는 PR 댓글에서 @copilot 멘션
```
보호 장치: Copilot 은 자신이 만든 `copilot/` 브랜치에만 push 하고, PR 을 요청한 사람은 그 PR 을 **승인할 수 없다** (독립 리뷰 강제). Actions 워크플로는 사람이 승인해야 실행된다.

## 5. Codex — PR 리뷰
> chatgpt.com/codex 에서 GitHub 저장소를 연결하고 Code review 를 켜야 한다.
Claude 또는 Copilot 이 만든 PR 에 댓글을 단다.
```
@codex review for prompt-injection risks in src/ai
```
Codex 는 AGENTS.md 의 `## Review guidelines` 를 따라 **P0 · P1** 코멘트를 단다. 수정 후에는 `@codex review` 를 다시 호출한다.
Codex 에게 구현까지 맡기려면 이슈나 PR 에 `@codex <작업 지시>` 로 요청한다 (codex/ 브랜치). 예: `@codex fix the failing test in spec/routes/test_getItems.py and update this PR` (`@codex fix` 는 클라우드 작업으로 수정하며 머지 권한은 없다).
> GitHub Issues 에 대한 `@codex` 할당은 공식 문서에서 확인되지 않았다 — 이슈 구현은 PR 댓글의 `@codex <작업 지시>` 나 Codex 클라우드에서 시작한다.

## 6. Antigravity (IDE 에이전트) — 트레일러
Manager view 에서 워크스페이스를 열고 "이슈 #33: POST /api/items/bulk-complete 구현. AGENTS.md 규칙을 따르고 테스트를 먼저 작성" 처럼 지시한다.
Artifacts(Task List · Implementation Plan · Walkthrough)를 검토·승인한 뒤, 통합 터미널에서 커밋에 트레일러를 붙인다.
```bash
git switch -c feat/33-bulk-complete
git add -A
git commit -m "feat(items): add bulk-complete API" \
  -m "Closes #33" -m "Assisted-by: Google Antigravity"
git push -u origin HEAD
# Walkthrough 요약을 PR 본문 Verification 에 첨부
gh pr create --draft --fill --body-file walkthrough.md --label agent:antigravity
```
로컬 IDE형 에이전트는 GitHub 에 흔적이 남지 않으면 측정에서 빠지므로 **트레일러와 `agent:antigravity` 라벨**로 표시한다.
Claude Code 가 만든 커밋에는 `Co-Authored-By: Claude ...` 트레일러가 자동으로 붙는다.

## 6-2. (참고) Jules · OpenHands 비교
직접 실행하지 않아도 되지만, 비교표(`compare-33.md`)에 아래 차이를 한 줄씩 적어 본다.
| 에이전트 | 실행 환경 | 시작 방법 |
|----------|-----------|-----------|
| Google Jules | Google Cloud VM (비동기) | 저장소 복제 → 작업 → 변경 리뷰, AGENTS.md 읽음 |
| OpenHands | 컨테이너 샌드박스 (러너 · Cloud · 자체 호스팅) | `@openhands` · `fix-me` 라벨 → PR, `review-this` 자동 리뷰 |

## 7. 비교
```bash
gh pr list --search "33 in:body" --state all \
  --json number,author,headRefName,additions,deletions,changedFiles,state
cp ../lab03_claude-code-automation/templates/compare.md compare-33.md
```
`compare-33.md` 를 채운다. 가장 나은 PR 하나만 **사람이** 머지하고 나머지는 이유를 적어 닫는다.

## ✅ 확인 포인트
- [ ] 리뷰: Codex 의 **P0 · P1** 코멘트
- [ ] Copilot PR: `copilot/` 브랜치
- [ ] 비교: **같은 이슈 PR 2건 이상**
- [ ] 표기: 라벨(`agent:*`) · `Co-authored-by` / `Assisted-by` 트레일러

## 평가 (루브릭)
에이전트 비교 (Lab 3–4) **15점** — 같은 이슈를 2종 이상의 에이전트로 수행한 PR 비교. 제출: 저장소 URL + `report.md`(PR 링크 · Actions 실행 링크 포함) · 팀별 10분 발표

## 과제 3 (앞부분)
같은 이슈를 2종 이상의 에이전트로 처리한 PR 과 `compare-33.md` 를 준비한다.
병합률 · 리뷰 시간 · 수정 요청 분석은 **Lab 5** 의 `measure.py` 로 이어서 한다.
