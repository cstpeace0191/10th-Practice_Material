# 실습 5. Lab 5 — 멀티 에이전트 협업 통합 실습: 스프린트와 병합률 측정

> 강의노트 SECTION 05 — Lab 5 (사람 1명 + 에이전트 3종이 한 저장소에서 협업, Todo Agent v0.3 스프린트) · 과제 3 (뒷부분)
> 평가: 측정·회고 리포트 (Lab 5) 20점 — 병합률·리뷰 시간·수정 요청 분석, 문헌과 비교한 해석
> Lab 3–4 까지 마친 저장소(`$MY_WORK`)에서 이어서 한다.

## 학습 목표
- **이슈 폼**으로 원자적 이슈를 분해한다
- 에이전트별로 배정하고, PR 에 **자동 라벨**(`agent:*`)을 붙인다
- **리뷰 체크리스트**로 병합한다
- **병합률 · 리뷰 시간 · 수정 요청 수**를 측정해 리포트로 남기고, 회고를 **규칙 파일 PR** 로 반영한다

## 스프린트 시나리오 (6단계)
① **분해** 사람이 기능을 원자적 이슈로 (이슈 폼) → ② **분류** `claude -p` 로 크기·준비도 자동 라벨 → ③ **배정** 에이전트별 → ④ **PR** 브랜치 접두사 · 자동 라벨 → ⑤ **게이트** CI · CodeQL · Claude 리뷰 · 담당자 승인 → ⑥ **측정** 병합률 · 리뷰 시간 · 재작업 비율

강의 슬라이드의 배정 예시:
| 이슈 | 작업 | 담당 | 이유 |
|------|------|------|------|
| #41 | `GET /api/items?completed=` 필터 | Codex | 범위 명확 · 소형 |
| #42 | `POST /api/items/bulk-complete` | Claude Code | 테스트 우선 절차 |
| #43 | backend README API 표 갱신 | Copilot | 문서화 PR 병합률 높음 |
| #44 | 인증 미들웨어 설계 | 사람 | 보안 · 아키텍처 결정 |

이 폴더의 `templates/sprint-v0.3-issues.md` 는 같은 취지의 7건 예시다 (번호는 저장소마다 다르다).

## 폴더 구성
| 경로 | 내용 |
|------|------|
| `overlay/.github/ISSUE_TEMPLATE/agent-task.yml` | 에이전트 작업 이슈 폼 (목표 · 수용 기준 · 크기 · 담당) |
| `overlay/.github/workflows/label-agent-pr.yml` | PR 작성자·브랜치·트레일러로 `agent:*` 라벨 자동 부착 |
| `overlay/scripts/agent_triage.sh` | 헤드리스 `claude -p` 로 열린 이슈 분류 → 담당·크기 추천 (APPLY=1 이면 라벨 부착). Lab 1 의 헤드리스 분류 스크립트와 같은 파일 |
| `overlay/measure.py` | `gh pr list` JSON → 주체별 병합률 · 리뷰 시간 · 수정 요청 Markdown 리포트 |
| `templates/sprint-v0.3-issues.md` | Sprint v0.3 이슈 분해 예시와 리뷰 체크리스트 |
| `sample/prs.sample.json` · `sample/report.sample.md` | 실습 전에 `measure.py` 를 돌려 볼 수 있는 예시 데이터와 결과 |

## 1. 이슈 폼 · 자동 라벨
```bash
cd ..                                       # 10th-Practice_Material 폴더
./apply-lab.sh "lab05_Agent and Google ADK"
cd "$MY_WORK"
git add .github/ISSUE_TEMPLATE/agent-task.yml
git add .github/workflows/label-agent-pr.yml
git add scripts/agent_triage.sh measure.py
git commit -m "chore: agent task form, PR auto-label, triage and metrics scripts"
git push
gh label create agent-task --color 5319e7 2>/dev/null || true
```
GitHub → Issues → New issue 에서 **에이전트 작업 (Agent task)** 폼이 보이는지 확인한다.
`templates/sprint-v0.3-issues.md` 의 이슈를 폼으로 4건 이상 만든다. 이슈 폼은 **한 이슈 = 한 PR**, 수용 기준은 테스트로 확인할 수 있는 문장으로 쓴다 (완료 조건 = 에이전트의 성공 기준, 수정 허용 파일 = 경계값).

## 2. 헤드리스 분류
```bash
./scripts/agent_triage.sh               # 미리보기: 이슈별 추천 담당 · 크기 · 이유
APPLY=1 ./scripts/agent_triage.sh       # agent:* · size:* 라벨과 triage 댓글 부착
```
추천을 그대로 따르지 말고 **사람이 확정**한다 (`gh issue edit <번호> --add-label/--remove-label`).

## 3. 배정 · 구현
| 담당 | 시작 방법 |
|------|-----------|
| claude | `gh issue edit <번호> --add-label agent-ready` (Lab 2) 또는 `claude -w ...` → `/fix-issue <번호>` (Lab 1) |
| copilot | `gh issue edit <번호> --add-assignee "@copilot"` (Lab 3–4) |
| codex | 이슈/PR 댓글 `@codex <작업 지시>` · 리뷰는 `@codex review` |
| human / antigravity | 직접 구현, 커밋에 `Assisted-by:` 트레일러 |

PR 이 열리면 `label-agent-pr.yml` 이 `agent:*` 라벨을 붙인다 (Actions 로그의 notice 로 판별 근거 확인). `pull_request_target` 이지만 코드를 checkout 하지 않고 API 만 쓴다.
CI · CodeQL · Claude 리뷰를 통과한 PR 중 아래 **리뷰 체크리스트**를 통과한 것만 사람이 머지한다 (묻지마 병합 금지 — 에이전트 PR 의 책임은 요청자와 승인자에게 있다).
- **의도·범위**: 이슈의 완료 조건을 모두 충족하는가 · 수정 허용 파일 밖을 건드리지 않았는가 · 요청하지 않은 리팩터링·의존성 추가는 없는가
- **증거**: Verification 에 실제 실행 결과가 있는가 · 새 동작마다 정상·오류 테스트가 있는가 · CI·CodeQL·커버리지 게이트 통과
- **보안**: 입력 검증·권한 확인 누락은 없는가 · 시크릿·로그 출력은 없는가 · 워크플로·규칙 파일 변경 여부
- **유지보수**: 복잡도가 불필요하게 늘지 않았는가 · 기존 패턴·명명 규칙을 따르는가 · 커밋 이력을 다음 사람이 이해할 수 있는가

## 4. 측정
먼저 예시 데이터로 연습해 본다.
```bash
python measure.py "../lab05_Agent and Google ADK/sample/prs.sample.json"
```
실제 저장소 데이터로:
```bash
gh pr list --state all --limit 500 \
  --json number,author,headRefName,state,createdAt,mergedAt,labels,reviews \
  > prs.json
python measure.py prs.json > report.md
gh issue create --title "Sprint v0.3 PR 리포트" --body-file report.md
```
기간을 줄이려면 `python measure.py prs.json --since 2026-12-07`.

**결과 해석** (`report.md` 의 회고 칸)
- 병합률만 보지 않는다 — 거절의 상당수는 워크플로 제약·사유 불명이다
- **수정 요청 수 = 리뷰 부담의 대리 지표**. 이슈 크기(`size/S·M·L`)별로 나눠 비교한다
- 슬라이드의 표는 예시 데이터다 (Claude 8건 88% · Codex 7건 71% · Copilot 5건 60% · Antigravity 6건 67% · Human 6건 100%) — 실제 저장소 값으로 교체한다

## 5. 회고 → 규칙 파일 PR
`report.md` 의 **회고** 칸을 채우고, 반복된 수정 요청을 막는 규칙을 `AGENTS.md` 에 추가해 PR 로 올린다.
```bash
git switch -c docs/agents-retro-v0.3
# AGENTS.md 수정
git commit -am "docs(agents): rules from sprint v0.3 retrospective"
git push -u origin HEAD && gh pr create --fill
```

## ✅ 확인 포인트
- [ ] 라벨: `agent:claude` · `agent:codex` · `agent:copilot` 이 PR 에 붙음
- [ ] `report.md`: 주체별 병합률
- [ ] 수정 요청 수 = 리뷰 부담 (병합률과 함께 해석)
- [ ] 회고 → 규칙 파일(AGENTS.md) PR

## 평가 (루브릭)
측정·회고 리포트 (Lab 5) **20점** — 병합률·리뷰 시간·수정 요청 분석, 문헌과 비교한 해석 (병합률 + 리뷰 시간 + 수정 요청 + 복잡도). 제출: 저장소 URL + `report.md`(PR 링크 · Actions 실행 링크 포함) · 팀별 10분 발표

## 과제 3 제출물 (`학번-이름-10week3.pdf`)
1. 같은 이슈를 2종 이상의 에이전트로 처리한 PR 비교 (`compare-<번호>.md`, Lab 3–4)
2. `measure.py` 로 만든 `report.md` (주체별 병합률 · 리뷰 시간 · 수정 요청)와 해석
3. 회고 결과를 반영한 AGENTS.md PR 링크
