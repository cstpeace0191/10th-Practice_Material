# measure.py 설명

`overlay/measure.py` 는 `gh pr list` 로 내려받은 PR 목록(JSON)을 읽어 **주체(에이전트)별 병합률, 리뷰 시간, 수정 요청 수**를 계산하고 Markdown 리포트로 출력하는 Python 스크립트다. 표준 라이브러리만 쓰므로 따로 설치할 것이 없다.

## 실행 방법

```bash
# 1) PR 데이터 내려받기
gh pr list --state all --limit 500 \
  --json number,author,headRefName,state,createdAt,mergedAt,labels,reviews > prs.json

# 2) 리포트 만들기
python measure.py prs.json > report.md
python measure.py prs.json --since 2026-12-01      # 이 날짜 이후 생성된 PR 만
```

실습 전에 `sample/prs.sample.json` 으로 먼저 돌려 보고 `sample/report.sample.md` 와 비교할 수 있다.

`--json` 에 넣는 필드(`number, author, headRefName, state, createdAt, mergedAt, labels, reviews`)를 빼면 해당 값이 비거나 판별이 틀어진다. 그대로 쓴다.

## 주체 판별 (`agent_of`)

위에서부터 처음 맞는 규칙이 적용된다.

| 순서 | 조건 | 결과 |
|------|------|------|
| 1 | `agent:*` 라벨이 있음 (라벨 이름의 `:` 뒤 값) | 그 값 (예: `agent:antigravity` → `antigravity`) |
| 2 | 작성자 로그인에 `copilot` 포함, 또는 브랜치가 `copilot/` 로 시작 | `copilot` |
| 3 | 작성자 로그인에 `codex` 포함, 또는 브랜치가 `codex/` 로 시작 | `codex` |
| 4 | 작성자 로그인이 `claude` 로 시작, 또는 브랜치가 `claude/` 로 시작 | `claude` |
| 5 | 그 외 | `human` |

라벨이 가장 우선이므로 `label-agent-pr.yml` 이 붙인 라벨이나 사람이 직접 붙인 라벨이 그대로 집계에 반영된다. 이 스크립트는 **커밋 트레일러는 읽지 않는다.** 트레일러로 판별하는 일은 `label-agent-pr.yml` 이 라벨로 바꿔 두는 방식으로 이어진다.

## 계산하는 값

| 지표 | 정의 |
|------|------|
| PR / merged / closed / open | 주체별 PR 수와 상태별 수. `MERGED` 이거나 `mergedAt` 이 있으면 merged, `CLOSED` 면 closed, 나머지는 open |
| 병합률 | merged / (merged + closed). 아직 열린 PR 은 분모에서 뺀다 |
| 첫 리뷰까지(h, 중앙값) | PR 생성부터 첫 리뷰 제출까지의 시간. 작성자 본인의 리뷰는 제외 |
| 머지까지(h, 중앙값) | PR 생성부터 머지까지의 시간. 머지된 PR 만 |
| 수정 요청 | 리뷰 상태가 `CHANGES_REQUESTED` 인 횟수 (작성자 본인 제외) |
| PR당 수정 요청 | 수정 요청 / PR 수 |
| 사람 리뷰 없이 머지 | 머지된 PR 중 사람 리뷰가 0건인 수. 리뷰어 로그인에 `[bot]`, `claude`, `codex`, `copilot` 가 들어 있으면 사람이 아닌 것으로 본다 |

## 출력 구성

1. **헤더**: 생성 시각, 대상 PR 수, 기간(`--since` 를 줬을 때)과 지표 정의
2. **주체별 요약 표**: 위 지표를 주체 한 줄씩. 순서는 claude, codex, copilot, antigravity, human 순이고 그 밖의 이름은 뒤에 가나다 순으로 붙는다
3. **PR 상세 표**: PR 번호, 주체, 상태, 브랜치, 첫 리뷰 시간, 수정 요청, 머지까지 시간
4. **해석 시 주의**: 병합률만 보지 말 것, 이슈 크기가 다르면 비교가 왜곡된다는 점, 사람 리뷰 없이 머지한 PR 이 있으면 게이트(CODEOWNERS, 브랜치 보호)를 점검할 것. 결정된 PR(merged + closed)이 5건 미만인 주체가 있으면 표본이 작다는 경고가 자동으로 추가된다
5. **회고 → 규칙 파일 PR**: 사람이 채우는 빈 항목(수정 요청 반복 이유 Top 3, `AGENTS.md` 추가 규칙, 다음 스프린트 배정 기준)

## 알아 둘 점

- **`antigravity` 는 라벨이 있어야 집계된다.** 작성자나 브랜치 규칙에는 없고 라벨 규칙(1순위)으로만 잡힌다. `agent:antigravity` 라벨이 없는 PR 은 `human` 으로 계산된다.
- **브랜치 이름이 라벨 없을 때의 판별 근거다.** `feature/ai-guard` 같은 이름은 어느 접두사에도 걸리지 않는다.
- **PR 수가 적으면 수치를 일반화하지 않는다.** 한두 건짜리 비교는 참고용이다. 같은 이슈를 여러 에이전트로 처리한 비교는 `compare.md` 템플릿에 따로 적는다.
- `--since` 는 `YYYY-MM-DD` 형식이며 UTC 자정 기준이다. PR 생성 시각 `createdAt` 으로 거른다.
- 입력 파일은 UTF-8(BOM 포함 가능)로 읽고, 출력은 UTF-8 로 고정한다. Windows 에서 `> report.md` 로 리다이렉트해도 한글이 깨지지 않게 하기 위해서다.
- `apply-lab.sh` 가 학생 저장소 루트로 복사하는 파일이며, 실행 전에 `git add measure.py` 로 커밋한다 (README 참고).
