## 배경
할 일 목록에서 우선순위가 높은 것만 골라 보고 싶다. 지금 `GET /api/items` 는 `q`, `category`, `registered` 로만 거를 수 있다.

## 요구사항
`GET /api/items` 에 `priority` 쿼리 파라미터를 추가한다.

## Acceptance criteria
- [ ] `GET /api/items?priority=high` 는 priority 가 `high` 인 항목만 돌려준다 (`medium`, `low` 도 동일)
- [ ] 허용되지 않은 값(`?priority=urgent`)은 **422** 를 돌려준다
- [ ] 기존 필터(`q`, `category`, `registered`)와 함께 쓰면 AND 조건으로 동작한다
- [ ] SQLite 와 PostgreSQL 저장소 모두 지원한다
- [ ] 새 동작마다 테스트가 있고, 기존 테스트는 모두 통과한다

## 범위 밖
- 클라이언트(UI) 변경
- 정렬 순서 변경
