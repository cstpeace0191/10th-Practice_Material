# 실습 2. Lab 2 — Claude Code GitHub Actions: @claude · 자동 리뷰 · 이슈→PR · 일일 리포트 · Auto-fix

> 강의노트 SECTION 03 — Lab 2 (GitHub App · claude.yml · 자동 리뷰 · 이슈→PR · 스케줄 리포트 · 보안·비용 통제) · Lab 2+ (Auto-fix)
> 평가: 에이전트 워크플로 (Lab 1–2) 20점 — CLAUDE.md, /fix-issue, claude.yml·리뷰 워크플로 동작 증거
> Lab 1 을 마친 저장소(`$MY_WORK`)에서 이어서 한다.

## 학습 목표
- Claude **GitHub App** 과 **시크릿** 설치 (`/install-github-app` 또는 수동)
- `claude.yml` 로 이슈·PR 댓글의 **@claude 대화형 실행** (`prompt` 가 없으면 멘션을 기다리는 대화형, 있으면 이벤트마다 도는 자동화)
- `claude-review.yml` 로 **자동 PR 리뷰** (인라인 코멘트, draft 건너뜀)
- `claude-implement.yml`: **agent-ready 라벨** → Lab 1 의 `/fix-issue` 로 구현 → draft PR
- `claude-daily.yml`: **스케줄**로 일일 저장소 리포트 이슈 생성
- **Auto-fix**: CI 가 녹색이 될 때까지 수정
- **보안·비용 통제**: `--allowedTools` · `--max-turns` · `timeout-minutes` · `concurrency` · 프롬프트에는 이슈 번호만

## 폴더 구성
이 실습의 워크플로 4개는 **`../lab03_claude-code-automation/overlay/.github/workflows/`** 에 있다 (강의 슬라이드의 경로와 같다).
이 폴더의 `overlay/` 에는 CI 와 Lab 1 · Lab 5 에서 쓰는 파일이 함께 들어 있다.

| 경로 | 용도 |
|------|------|
| `../lab03_claude-code-automation/overlay/.github/workflows/claude.yml` | `@claude` 멘션 → Claude Code 실행 (claude/ 브랜치 + PR 링크) |
| `../lab03_claude-code-automation/overlay/.github/workflows/claude-review.yml` | 자동 PR 리뷰 — draft 건너뜀, `backend/**` · `client/src/**` 변경만 |
| `../lab03_claude-code-automation/overlay/.github/workflows/claude-implement.yml` | `agent-ready` 라벨 → `/fix-issue` → draft PR |
| `../lab03_claude-code-automation/overlay/.github/workflows/claude-daily.yml` | 평일 09:00 KST 일일 리포트 이슈 (`workflow_dispatch` 수동 실행 가능) |
| `overlay/.github/workflows/ci.yml` | 백엔드 pytest (Auto-fix 의 기준) |
| `overlay/.github/workflows/claude-agent-ready.yml` | `claude-implement.yml` 과 **같은 라벨**에 반응하는 대체 구현 — **둘 중 하나만** 설치한다 (슬라이드는 `claude-implement.yml`) |
| `overlay/.claude/commands/fix-issue.md` · `settings.json` · `scripts/agent_triage.sh` · `.claude/workflows/audit-endpoints.js` | Lab 1 · 1+ 에서 쓰는 파일 (슬라이드가 이 경로로 보여 준다). 사용법은 [Lab 1 README](../lab01_issue-to-draft-pr/README.md) |
| `overlay/.github/workflows/build-*` · `promote` · `publish` · `deploy*` · `ci-build-promote-publish.*` | 빌드·배포 계열 — 이 강의의 Lab 1~5 슬라이드에는 나오지 않는다 (Lab 2 와 무관) |
| `issues/issue-31-unify-404.md` | 이슈 본문: 404 응답 통일 |

> ⚠️ `./apply-lab.sh lab02_claude-actions` 는 `overlay/` 의 **모든 파일**을 복사하므로 위의 빌드·배포 워크플로와 `claude-agent-ready.yml` 까지 들어온다.
> 이 실습에서는 `apply-lab.sh` 대신 아래 2절의 `cp` 로 필요한 파일만 복사한다.

## 1. GitHub App · 시크릿 설치
```bash
cd "$MY_WORK"
claude
> /install-github-app
```
저장소 관리자 권한과 `gh` 로그인이 필요하다. App 설치 → 시크릿 저장 → `claude.yml` 을 담은 PR 생성까지 안내한다. 끝나면 시크릿을 확인한다.
```bash
gh secret list          # ANTHROPIC_API_KEY (또는 CLAUDE_CODE_OAUTH_TOKEN) 확인
```
수동 설치: <https://github.com/apps/claude> 설치 → `gh secret set ANTHROPIC_API_KEY` (구독이면 `claude setup-token` → `CLAUDE_CODE_OAUTH_TOKEN`).
> `/install-github-app` 이 만든 워크플로 PR 은 닫고 이 실습의 `claude.yml` 을 쓴다 (같은 역할).
> 구독 계정 토큰이면 각 워크플로의 `anthropic_api_key:` 줄을 `claude_code_oauth_token:` 으로 바꾼다.

## 2. 워크플로 복사 · 푸시
```bash
cd "$MY_WORK"
SRC=../lab03_claude-code-automation/overlay/.github/workflows
mkdir -p .github/workflows
cp "$SRC"/claude.yml "$SRC"/claude-review.yml "$SRC"/claude-implement.yml "$SRC"/claude-daily.yml .github/workflows/
cp ../lab02_claude-actions/overlay/.github/workflows/ci.yml .github/workflows/
git add .github/workflows/
git commit -m "ci: add Claude Code workflows and backend CI"
git push
```
- `claude-implement.yml` 은 Lab 1 의 `.claude/commands/fix-issue.md` 를 그대로 재사용한다 → Lab 1 의 파일이 저장소에 커밋되어 있어야 한다
- 저장소 Settings → Actions → General → Workflow permissions: **Read and write** + *Allow GitHub Actions to create and approve pull requests* 체크

## 3. 대화형: 이슈 댓글로 @claude
먼저 동작만 확인한다. 아무 이슈에 댓글을 단다.
```
@claude 이 저장소의 테스트 구조를 설명해줘
```
이어서 실제 작업을 시킨다.
```bash
gh issue create --title "404 응답 메시지 통일" \
  --body-file ../lab02_claude-actions/issues/issue-31-unify-404.md
```
이슈(아래에서는 **#31** 로 가정)에 댓글을 단다.
```
@claude 404 응답 메시지를 통일하고 테스트를 추가해줘
```
- **Actions** 탭에서 `Claude Code` 실행 확인 — Claude 는 같은 댓글을 갱신하며 진행 상황을 보고한다
- 기본 동작은 `claude/` 브랜치 커밋 + **PR 만들기 링크**까지다. PR 은 사람이 만든다 (Claude 는 병합 · 리베이스 · force push 를 하지 않는다)

## 4. 자동 리뷰
2절에서 `claude-review.yml` 이 이미 설치되어 있다. 3절의 링크로 PR 을 만들고 **Ready for review** 로 바꾸면 리뷰가 돈다 (draft 는 건너뜀).
PR 의 Files changed 탭에서 `[P0]/[P1]` **인라인 코멘트**를 확인한다. 문제가 없으면 요약 댓글 1건만 달린다.
> 포크 PR 에는 시크릿이 전달되지 않으므로 같은 저장소 브랜치의 PR 만 리뷰된다.

## 5. 라벨 → 구현 PR (`claude-implement.yml`)
3절과 다른 이슈에 라벨을 붙인다. 예: Lab 1 의 일괄 완료 이슈(아직 PR 이 없으면).
```bash
gh issue edit 32 --add-label agent-ready      # 32 = 자신의 이슈 번호 (슬라이드는 31)
gh run watch --exit-status                    # 실행이 끝날 때까지 지켜보기
gh pr list --head "claude/"                   # claude/issue-<번호> 브랜치의 draft PR
```
- 프롬프트는 `/fix-issue <이슈 번호>` 뿐이다 (이슈 제목·본문을 넣지 않는다 — 프롬프트 인젝션 방지)
- 라벨은 쓰기 권한자만 붙일 수 있어 1차 통제가 된다. 생성된 PR 도 CI · CODEOWNERS 게이트를 거친다
- `GITHUB_TOKEN` 으로 만든 PR 은 `ci.yml` 을 자동 실행하지 않는다 → CI 가 안 돌면 빈 커밋을 push 하거나 PAT · App 토큰을 쓴다

## 6. 스케줄 리포트 (`claude-daily.yml`)
```bash
gh workflow run "Daily Report"                # 수동 실행 (workflow_dispatch)
gh run watch --exit-status
gh issue list --search "Daily Report in:title"
```
- 평일 09:00 KST(UTC 00:00)에 어제 병합된 PR · 실패한 CI · 7일 이상 열린 PR 을 `Daily Report YYYY-MM-DD` 이슈로 등록한다
- `prompt` 가 있으므로 **자동화 모드**로 실행된다. 공개 저장소는 60일 동안 활동이 없으면 스케줄이 비활성화된다
- Lab 5 의 병합률 측정과 연계된다

## 7. Auto-fix — CI 녹색까지 (Lab 2+)
PR 의 CI 가 빨간색일 때 두 가지 방법이 있다.
- **GitHub 에서**: PR 댓글로 `@claude CI 실패 로그를 보고 고쳐줘`
- **Claude Code 에서 (PR 브랜치)**:
  ```bash
  gh pr checkout <PR 번호>
  claude
  > /autofix-pr
  ```
  > `/autofix-pr` 는 클라우드 세션에서 PR 을 지켜보며 CI 실패 · 리뷰 코멘트를 고치는 기능이다 (Claude GitHub App · `gh` 인증 · Claude Code on the web 필요, Pro·Max·Team·Enterprise).
  > 계정·버전에 따라 없을 수 있으니, 없으면 `> 이 PR 의 실패한 CI 로그를 gh 로 읽고 고쳐서 push 해줘` 로 같은 일을 시킨다.

CI 가 녹색이 되면 **사람이** 리뷰하고 머지한다.

## 8. 보안 · 비용 통제 점검
| 통제 | 이 실습에서 확인할 곳 |
|------|----------------------|
| 트리거 권한 | 쓰기 권한 사용자만 실행 (기본). 외부인 댓글로는 실행되지 않는다 |
| 도구 제한 | `claude_args` 의 `--allowedTools` / `--disallowedTools` (`claude-implement.yml`) |
| 반복 제한 | `--max-turns`, 각 워크플로의 `timeout-minutes` |
| 동시성 | `concurrency` — 이슈별 그룹으로 중복 실행 방지 |
| 프롬프트 인젝션 | 이슈 · PR 본문은 신뢰할 수 없는 입력 — 프롬프트에는 번호만, 결과는 사람이 리뷰 |
| 비용 | Actions 실행 시간 + API 토큰 이중 과금. CLAUDE.md 는 매 실행마다 읽히므로 간결하게 |

## ✅ 확인 포인트
- [ ] Actions 탭: `Claude Code` 실행 성공
- [ ] PR: Claude 의 **인라인 리뷰 코멘트**
- [ ] 브랜치: `claude/` 커밋 + PR 링크
- [ ] `agent-ready` 라벨 → draft PR (`claude-implement.yml` 만 설치했는지 확인)
- [ ] `Daily Report` 이슈 생성 (수동 실행)
- [ ] Auto-fix: CI 녹색까지 수정

## 과제 2 제출물 (`학번-이름-10week2.pdf`)
1. `@claude` 멘션 댓글과 Claude 의 응답(브랜치·PR 링크) 화면
2. 인라인 리뷰 코멘트가 달린 PR 화면
3. Actions 실행 링크 (Claude Code · Claude Code Review · CI)

## 문제 해결
| 증상 | 확인 |
|------|------|
| 워크플로가 안 돈다 | 워크플로 파일이 **기본 브랜치(main)** 에 있어야 댓글·라벨 이벤트가 동작한다 |
| `401`/인증 오류 | `gh secret list` 로 시크릿 이름 확인, 워크플로의 시크릿 이름과 일치하는지 |
| Claude 가 push 를 못 한다 | Settings → Actions → General → Workflow permissions: **Read and write** |
| 리뷰가 안 달린다 | PR 이 draft 인지 확인 (`gh pr ready <번호>`), 변경 경로가 `backend/**` · `client/src/**` 인지 |
| 같은 이슈를 두 번 처리한다 | `claude-agent-ready.yml` 과 `claude-implement.yml` 이 함께 설치됨 → 하나만 남긴다 |
