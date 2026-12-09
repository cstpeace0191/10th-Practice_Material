## 배경
없는 항목을 다룰 때 API 응답이 제각각이다.
- `PUT /api/items/{id}`, `POST /api/items/{id}/classify` → 404 `{"detail": "Item not found"}`
- `DELETE /api/items/{id}` → 없는 id 여도 **200**

## 요구사항
없는 항목에 대한 응답을 404 와 같은 메시지로 통일한다.

## Acceptance criteria
- [ ] `DELETE /api/items/{없는 id}` → **404** `{"detail": "Item not found"}`
- [ ] 404 메시지 문자열은 한 곳(상수)에서 정의하고 세 라우트가 함께 쓴다
- [ ] 있는 항목 삭제는 지금처럼 200
- [ ] 바뀐 동작마다 테스트가 있고, 기존 테스트는 모두 통과한다

## 범위 밖
- `bulk-delete` 동작 변경 (없는 id 는 계속 무시)
- 클라이언트 변경
