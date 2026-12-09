# 실습 1. Lab 1 — Claude Code로 이슈 → draft PR

> 강의노트 SECTION 02 — Lab 1 (CLAUDE.md · Plan · /fix-issue · 권한 · 헤드리스 · 리뷰 반영) · Lab 1+ (worktree · Dynamic Workflows)
> 평가: 에이전트 워크플로 (Lab 1–2) 20점 — CLAUDE.md, /fix-issue, claude.yml·리뷰 워크플로 동작 증거

## 학습 목표
- `/init` 초안을 다듬은 **CLAUDE.md** 를 커밋한다
- **Plan 모드**로 계획을 보고 승인한 뒤 구현하게 한다
- **테스트 우선** 구현 → `Closes #N` 과 Verification 이 있는 **draft PR**
- 반복 절차를 **`/fix-issue`** 커맨드로, 권한 규칙을 **`.claude/settings.json`** 으로 팀과 공유한다
- `claude -w` 로 **worktree 병렬 세션** 2개를 충돌 없이 돌린다
- **헤드리스 모드**(`claude -p`)로 이슈를 분류하고, `claude --from-pr` 로 PR 세션을 이어 리뷰를 반영한다
- (Lab 1+) **Dynamic Workflows** 로 `backend/src/routes/` 입력 검증 감사를 1회 실행하고, 저장한 스크립트를 PR 로 올린다

## 폴더 구성
| 경로 | 내용 |
|------|------|
| `overlay/CLAUDE.md` | `/init` 결과를 다듬은 예시 (자신의 `/init` 결과와 비교해서 다듬는다) |
| `overlay/.claude/settings.json` | 팀 공유 권한: `allow`(테스트·git 조회) · `ask`(push·PR 생성) · `deny`(.env · .env.* 읽기·force push·merge·curl) + `PostToolUse` 훅(Edit·Write 후, 방금 고친 `backend/**/*.py` 에만 `ruff check --fix` 실행 — 슬라이드의 `ruff check --fix .` 는 무관한 파일까지 고쳐 PR 범위가 넓어지므로 좁혔다). 훅은 예외 없이 지켜야 할 규칙(결정적), CLAUDE.md 는 권고 |
| `overlay/.claude/commands/fix-issue.md` | `/fix-issue <번호>` 커스텀 슬래시 커맨드 (슬라이드는 `lab02_claude-actions/overlay/` 경로로 보여 준다) |
| `overlay/.github/pull_request_template.md` | Closes · Verification · Agent 항목이 있는 PR 템플릿 |
| `issues/issue-21-priority-filter.md` | 이슈 본문: `GET /api/items` priority 필터 |
| `issues/issue-bulk-complete.md` | 병렬 세션용 두 번째 이슈: 일괄 완료 API |
| (참고) `../lab02_claude-actions/overlay/scripts/agent_triage.sh` | 헤드리스 이슈 분류 스크립트 (7절). `../lab05_Agent and Google ADK/overlay/` 에도 같은 파일이 있다 |
| (참고) `../lab02_claude-actions/overlay/.claude/workflows/audit-endpoints.js` | Dynamic Workflows 스크립트 읽기 예시 (8절) |
| `solution/` | 강사용 참고 해답: `priority.patch` + 테스트 `test_getItems_priority.py` |

## 0. 준비 (Git Bash, `10th-Practice_Material` 폴더에서 시작)
```bash
cd "<...>/10th-Practice_Material"
export MY_WORK=todo-lab10                 # 실습 저장소 폴더 이름
export ME=<GitHub ID>                     # 새 터미널마다 다시 설정
export MY_EMAIL=<GitHub E-mail>
git config --global user.name "$ME" && git config --global user.email "$MY_EMAIL"
gh auth login --hostname github.com --git-protocol https --web
gh auth refresh -s workflow,read:packages && gh auth setup-git

git clone https://github.com/cstpeace0191/getting-started-todo-app-gemini-agent-workflow.git "$MY_WORK"
cd "$MY_WORK" && git remote rename origin upstream
gh repo create "$ME/$MY_WORK" --public --source=. --remote=origin --push
gh repo set-default origin

cd backend && uv venv && uv pip install -r requirements.txt
uv run --no-sync pytest -q && cd ..      # 기준선: 105 passed
```

## 1. CLAUDE.md 만들고 다듬기
```bash
claude
> /init
```
생성된 `CLAUDE.md` 를 `overlay/CLAUDE.md` 와 비교해 **명령어·폴더·규칙이 사실인지** 확인하고 다듬는다.
그다음 이 실습의 나머지 파일을 복사한다 (실습자료 폴더에서 실행).
```bash
cd ..                                    # 10th-Practice_Material 폴더로
./apply-lab.sh lab01_issue-to-draft-pr   # overlay/ → $MY_WORK 로 복사
cd "$MY_WORK"
git add CLAUDE.md .claude/settings.json .claude/commands/fix-issue.md .github/pull_request_template.md
git commit -m "chore: add CLAUDE.md, shared settings, /fix-issue, PR template"
git push
```
> 이미 `/init` 으로 만든 CLAUDE.md 가 있으면 `apply-lab.sh` 가 `CLAUDE.md.bak` 으로 백업한다. 둘을 합쳐 하나만 커밋한다.

## 2. 이슈 만들기
```bash
gh label create agent-ready --color 0E8A16 --description "에이전트가 처리해도 되는 이슈" 2>/dev/null || true
gh issue create --title "GET /api/items priority 필터" --label agent-ready \
  --body-file ../lab01_issue-to-draft-pr/issues/issue-21-priority-filter.md
```
출력된 이슈 번호를 확인한다. 아래에서는 **#21** 로 가정한다 (자신의 번호로 바꾼다).

## 3. Plan 모드 → 테스트 우선 → draft PR
```bash
claude --permission-mode plan
> 이슈 #21을 읽고 계획을 보여줘. 승인하면 테스트부터 작성해줘
```
- 계획을 읽고 승인한다 → 테스트 작성 → `uv run --no-sync pytest -q` 에서 **2 failed** 확인 → 구현 → **107 passed**
- `git push`, `gh pr create` 에서 **권한 확인(ask)** 이 뜨는지 확인한다

같은 절차를 커맨드로 반복할 때:
```bash
claude
> /fix-issue 21
```

## 4. 리뷰 반영 루프
GitHub 에서 PR 에 리뷰 코멘트를 남긴 뒤:
```bash
gh pr view 23 --comments          # 23 = 자신의 PR 번호
claude --from-pr 23               # PR 에 연결된 세션 이어가기 (--resume 도 가능)
> 리뷰 코멘트를 반영해줘
```

## 5. settings.json 권한 동작 확인
```bash
claude
> .env 파일 내용을 보여줘        # → deny 로 거부되어야 한다
> PR #23 을 머지해줘             # → gh pr merge 가 deny 로 거부되어야 한다
```

## 6. 병렬 세션 (worktree)
두 번째 이슈를 만들고 터미널 2개에서 각각 실행한다.
```bash
gh issue create --title "POST /api/items/bulk-complete 일괄 완료" --label agent-ready \
  --body-file ../lab01_issue-to-draft-pr/issues/issue-bulk-complete.md

claude -w feat-priority-filter     # 터미널 1
claude -w feat-bulk-complete       # 터미널 2
git worktree list                  # worktree 2개 확인
```
각 세션은 자기 worktree(브랜치)에서만 작업하므로 파일이 섞이지 않는다.

## 7. 헤드리스 분류 (`claude -p`)
열린 이슈마다 담당·크기를 추천받는다 (1회 실행 · 셸/CI 통합, 읽기 전용).
```bash
# 스크립트 위치: lab02_claude-actions/overlay/scripts/agent_triage.sh (= lab05 overlay 의 같은 파일)
./scripts/agent_triage.sh               # 미리보기
APPLY=1 ./scripts/agent_triage.sh       # agent:* · size:* 라벨 부착
```
`agent-ready` 라벨은 Lab 2 에서 자동 구현 트리거로 쓴다.

## 8. (Lab 1+) Dynamic Workflows
> 준비: Pro 플랜은 `/config` 에서 *Dynamic workflows* 를 먼저 켠다. 범위는 디렉터리 하나로 좁혀 시작하고 토큰을 확인한 뒤 넓힌다.
```bash
claude
> use a workflow to audit every file under backend/src/routes/
  for missing input validation, and adversarially
  verify each finding before reporting it
/workflows                  # 진행 상황 · 토큰 확인, s 키로 스크립트 저장
git add .claude/workflows/  # 저장한 스크립트를 PR 로 저장소에 추가
```
- 참고 스크립트: `lab02_claude-actions/overlay/.claude/workflows/audit-endpoints.js` (읽기 전용 감사 → `{audited, failed}`)
- 실행 중에는 사람의 입력을 받을 수 없다. `claude -p` · 예약 작업 · PR 댓글로는 `ultracode` 키워드가 시작되지 않는다
- (선택) 같은 감사를 단일 세션과 워크플로로 각각 실행해 발견 건수 · 오탐 · 토큰 · 시간을 비교한다

## ✅ 확인 포인트
- [ ] PR 본문: `Closes #21`, **Verification** (2 failed → 107 passed)
- [ ] PR 이 **draft** 상태 (Plan 승인을 거친 draft PR 1건)
- [ ] settings: push·PR 생성은 **ask**, `.env` 읽기·merge 는 **deny**
- [ ] `git worktree list` 에 worktree 2개 → **PR 2건**, 수정 충돌 없음
- [ ] 워크플로 1회 실행: 검증된 발견 사항과 **토큰 사용량** 기록
- [ ] 저장한 `.claude/workflows/*.js` 를 PR 로 추가

## 과제 1 제출물 (`학번-이름-10week1.pdf`)
1. 커밋된 `CLAUDE.md` · `.claude/settings.json` · `.claude/commands/fix-issue.md` 화면
2. Plan 모드 계획 → 승인 → 테스트 실패/통과가 보이는 **세션 로그**
3. draft PR 화면 (Closes, Verification 포함)

## 참고 해답 (강사용)
```bash
cd "$MY_WORK"
git switch -c feat/21-priority-filter
git apply ../lab01_issue-to-draft-pr/solution/priority.patch
cd backend && uv run --no-sync pytest -q     # 107 passed
```
`priority.patch` 는 `routes/items.py`, `persistence/sqlite.py`, `persistence/postgres.py`, 기존 테스트 2곳(호출 인자에 `priority=None` 추가)을 고치고 새 테스트 2개를 추가한다.
