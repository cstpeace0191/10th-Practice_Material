# Sprint v0.3 — 원자적 이슈 분해 예시

각 줄을 `.github/ISSUE_TEMPLATE/agent-task.yml` 이슈 폼으로 1건씩 만든다 (한 이슈 = 한 PR).
담당은 `./scripts/agent_triage.sh` 추천을 보고 사람이 확정한다.

| # | 제목 | 수용 기준 요약 | 크기 | 추천 담당 |
|---|------|----------------|:---:|-----------|
| 1 | `GET /api/items?completed=` 필터 | true/false 로 거르기, 잘못된 값 422, sqlite·postgres | S | claude |
| 2 | `POST /api/items/bulk-complete` | ids 1~1000, `{"updated": n}`, 없는 id 무시 | M | claude |
| 3 | 404 메시지 상수화 | `"Item not found"` 를 상수 1곳에서, 세 라우트가 사용 | S | copilot |
| 4 | `GET /api/categories` 에 priority 별 개수 추가 | 기존 응답 호환 유지, 테스트 | M | codex |
| 5 | README 에 API 필터 표 추가 | q·category·registered·priority·completed 설명 | S | copilot |
| 6 | 저장소 계층 중복 정리 | sqlite/postgres 공통 조건 빌더, 동작 변화 없음(기존 테스트 통과) | M | codex 리뷰 + human |
| 7 | AI 분류 프롬프트 인젝션 점검 | 이름에 지시문을 넣어도 분류만 수행, 회귀 테스트 | M | human |

## 스프린트 규칙
- PR 은 draft 로 시작 → CI 녹색 → 사람 리뷰 체크리스트 통과 → 사람이 머지
- 리뷰 체크리스트: 수용 기준 충족 · 새 테스트가 동작을 검증 · sqlite/postgres 동시 수정 · 범위 밖 변경 없음 · 비밀 값 없음
- 스프린트 끝에 `measure.py` 리포트를 이슈로 올리고, 회고 결과를 AGENTS.md PR 로 반영한다
