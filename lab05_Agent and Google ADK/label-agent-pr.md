# label-agent-pr.yml 설명

`overlay/.github/workflows/label-agent-pr.yml` 은 PR 이 열릴 때 **PR 을 만든 주체(에이전트)를 판별해 `agent:*` 라벨을 자동으로 붙이는** GitHub Actions 워크플로다. `measure.py` 가 이 라벨로 주체별 병합률을 계산한다.

## 트리거와 권한

| 항목 | 값 | 설명 |
|------|----|------|
| 이벤트 | `pull_request_target` | 포크에서 온 PR 에도 라벨을 붙이기 위해 사용한다. |
| 타입 | `opened`, `reopened`, `synchronize` | PR 생성, 재오픈, 새 커밋 푸시 때 실행된다. |
| 권한 | `pull-requests: write`, `issues: write`, `contents: read` | 라벨 생성과 부착, 커밋 목록 조회에 필요한 최소 권한이다. |

`pull_request_target` 은 base 브랜치의 권한과 시크릿으로 실행되므로 보통 위험하다. 이 워크플로는 **PR 코드를 checkout 하지 않고 API 만 호출**하기 때문에 안전하다. 나중에 checkout 단계를 넣으면 이 전제가 깨진다.

## 판별 순서

위에서부터 처음 맞는 조건이 적용된다. 모두 해당하지 않으면 `human` 이다.

| 순서 | 조건 | 결과 라벨 |
|------|------|-----------|
| 1 | 작성자 로그인에 `copilot` 포함, 또는 브랜치가 `copilot/` 로 시작 | `agent:copilot` |
| 2 | 작성자 로그인에 `codex` 포함, 또는 브랜치가 `codex/` 로 시작 | `agent:codex` |
| 3 | 작성자 로그인이 `claude` 로 시작, 또는 브랜치가 `claude/` 로 시작 | `agent:claude` |
| 4 | 커밋 메시지에 `Assisted-by: Google Antigravity` | `agent:antigravity` |
| 5 | 커밋 메시지에 `Co-authored-by: Claude` | `agent:claude` |
| 6 | 커밋 메시지에 `Co-authored-by:` 가 있고 `codex` 또는 `openai` 포함 | `agent:codex` |
| 7 | 커밋 메시지에 `Co-authored-by:` 가 있고 `copilot` 포함 | `agent:copilot` |
| 8 | 위에 해당 없음 | `agent:human` |

- 비교는 모두 소문자로 바꿔서 한다. 커밋은 PR 의 전체 커밋(최대 100개씩 페이지 단위로 전부)을 읽는다.
- 1~3 은 작성자와 브랜치 이름으로 판별하고, 4~7 은 커밋 트레일러로 판별한다. 작성자가 사람이어도 에이전트가 쓴 커밋의 트레일러를 보고 구분할 수 있다.

## 라벨 처리

1. 라벨 `agent:<주체>` 가 저장소에 없으면 만든다. 색은 claude `7057ff`, codex `1d76db`, copilot `0e8a16`, antigravity `fbca04`, human `cccccc` 이다.
2. PR 에 이미 `agent:*` 라벨이 있으면 **사람이 붙인 것으로 보고 그대로 둔다.** 라벨을 새로 붙이지 않는다.
3. 없으면 판별한 라벨을 붙이고, Actions 로그에 notice 로 `PR #번호: 라벨 (author=…, branch=…)` 를 남긴다. 판별 근거는 이 로그에서 확인한다.

## 사용할 때 알아 둘 점

- **브랜치 이름이 판별에 영향을 준다.** `feature/ai-guard` 같은 이름은 접두사 규칙에 걸리지 않으므로, 커밋 트레일러도 없으면 `agent:human` 이 된다. 에이전트별 비교를 하려면 브랜치 접두사(`codex/…`, `claude/…`)나 트레일러를 맞춰 두는 것이 좋다.
- **수동 라벨이 우선한다.** `gh pr create --label agent:antigravity` 처럼 직접 붙이면 워크플로는 그 라벨을 유지한다. 잘못 붙인 라벨은 직접 떼어야 다시 판별된다.
- **트레일러 판별은 커밋이 올라온 뒤에 정확해진다.** `synchronize` 에서도 실행되지만 이미 `agent:*` 라벨이 있으면 바뀌지 않으므로, 처음 열 때의 커밋 기준으로 정해진다.
- 라벨 이름 `agent:*` 는 `measure.py` 의 집계 기준과 같아야 한다. 이름을 바꾸면 양쪽을 함께 고친다.

## 적용 방법

`apply-lab.sh` 로 `overlay/` 가 학생 저장소에 복사된 뒤, 이 파일을 커밋하고 푸시해야 동작한다 (README 의 `git add .github/workflows/label-agent-pr.yml` 단계). 워크플로 파일은 기본 브랜치에 있어야 `pull_request_target` 이 실행된다.
