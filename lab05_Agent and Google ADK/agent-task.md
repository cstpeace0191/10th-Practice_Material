# agent-task.yml 설명

`agent-task.yml` 은 GitHub 이슈 양식(Issue Form)이다. 에이전트(Claude, Codex, Copilot 등)에게 맡길 **원자적 작업 1건**을 같은 형식으로 적게 만든다. 원칙은 **한 이슈 = 한 PR** 이고, 하루 안에 사람이 리뷰할 수 있는 크기로 쪼갠다.

## 양식 메타데이터

| 키 | 값 | 의미 |
|----|----|------|
| `name` | 에이전트 작업 (Agent task) | 새 이슈 선택 화면에 보이는 양식 이름 |
| `description` | 에이전트에게 맡길 수 있는 원자적 작업 1건 | 양식 이름 아래 설명 |
| `title` | `[task] ` | 이슈 제목 앞에 미리 채워지는 접두사 |
| `labels` | `agent-task` | 이슈 생성 시 자동으로 붙는 라벨 |

`agent-task` 라벨이 저장소에 없으면 라벨이 붙지 않으므로 먼저 만들어 둔다 (`gh label create agent-task`).

## 입력 항목 (body)

| id | 종류 | 라벨 | 필수 | 설명 |
|----|------|------|------|------|
| (없음) | markdown | 안내문 | - | "한 이슈 = 한 PR", 수용 기준은 테스트로 확인할 수 있는 문장으로 쓰라는 안내. 입력값이 아니다. |
| `goal` | textarea | 목표 | 예 | 무엇을, 왜 하는지. |
| `acceptance` | textarea | 수용 기준 | 예 | 체크박스로 쓴다. 각 항목이 테스트 1개 이상이 되도록 한다. 기본값에 "새 동작마다 테스트가 있고, 기존 테스트는 모두 통과한다"가 들어 있다. |
| `files` | input | 바꿀 것으로 예상되는 파일 | 아니오 | 에이전트가 범위를 잡는 힌트. 예: `backend/src/routes/items.py` |
| `out_of_scope` | textarea | 범위 밖 | 아니오 | 건드리면 안 되는 영역. 예: 클라이언트(UI) 변경 |
| `size` | dropdown | 크기 | 예 | S (파일 1~2개, 1시간 이내), M (파일 3~5개, 반나절), L (쪼개야 함) |
| `agent` | dropdown | 담당 | 아니오 | 미정, claude, codex, copilot, human. `default: 0` 이므로 첫 항목인 "미정"이 기본 선택이다. |

## 사용 방법

- 작성자는 목표와 수용 기준을 먼저 쓰고, 크기를 고른다. 크기가 **L** 이면 한 PR 로 끝나지 않는다는 뜻이므로 이슈를 쪼갠 뒤 다시 올린다.
- 담당을 비워 두면(`미정`) `agent_triage.sh` 가 에이전트를 추천한다. 이 스크립트는 이 양식이 아니라 별도 파일이다.
- 수용 기준의 체크박스는 PR 리뷰 때 그대로 확인 목록이 된다.
- `범위 밖` 과 `바꿀 파일` 은 비교표의 "범위 밖 변경" 항목을 판단하는 기준으로도 쓴다.

## 파일 위치

- 양식 본체: `overlay/.github/ISSUE_TEMPLATE/agent-task.yml` (`apply-lab.sh` 가 학생 저장소로 복사한다)
- 이 설명 파일은 `overlay/` 밖에 둔다. `overlay/.github/ISSUE_TEMPLATE/` 안에 `.md` 가 있으면 GitHub 가 구형 이슈 템플릿으로 인식해 새 이슈 선택 화면에 보이고, 학생 저장소에도 복사되기 때문이다.
