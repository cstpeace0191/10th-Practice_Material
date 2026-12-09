## 배경
선택한 여러 할 일을 한 번에 완료 처리하고 싶다. 지금은 일괄 **삭제**(`POST /api/items/bulk-delete`)만 있다.

## 요구사항
`POST /api/items/bulk-complete` 엔드포인트를 추가한다.

## Acceptance criteria
- [ ] 요청 본문 `{"ids": ["...", "..."]}` (1~1000개, `bulk-delete` 와 같은 제약)
- [ ] 해당 항목들의 `completed` 를 `true` 로 바꾸고 `{"updated": <바뀐 개수>}` 를 돌려준다
- [ ] 없는 id 는 무시하고 개수에서 뺀다. 빈 배열은 422
- [ ] SQLite 와 PostgreSQL 저장소 모두 지원한다
- [ ] 새 동작마다 테스트가 있고, 기존 테스트는 모두 통과한다

## 범위 밖
- 클라이언트(UI) 버튼 추가
- 완료 취소(bulk-uncomplete)
