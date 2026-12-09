# Todo-Agent — Claude Code 작업 규칙

> `/init` 초안을 사람이 다듬은 버전이다. 사실과 다르면 이 파일부터 고치고 커밋한다.

## 프로젝트 개요
- **backend/**: FastAPI (Python 3.14). 진입점 `backend/src/main.py`, 라우트 `src/routes/`, 모델 `src/models.py`
- **저장소**: 기본은 SQLite, `POSTGRES_HOST` 가 있으면 PostgreSQL (`src/persistence/__init__.py` 가 선택)
  - 저장소 함수를 바꾸면 **sqlite.py 와 postgres.py 를 함께** 고친다
- **AI 분류**: `src/ai/` (Google ADK + LiteLLM). 테스트에서는 항상 mock 한다 — 실제 API 호출 금지
- **client/**: React + Vite + TypeScript. 빌드 결과는 `backend/src/static/` 으로 복사된다 (직접 수정 금지)

## 자주 쓰는 명령
```bash
# 최초 1회: uv sync 대신 requirements.txt 로 설치 (pytest 등은 requirements.txt 에만 있음)
cd backend && uv venv && uv pip install -r requirements.txt
cd backend && uv run --no-sync pytest -q          # 전체 테스트 (spec/)
cd backend && uv run --no-sync pytest -q spec/routes/test_getItems.py
cd backend && uv run --no-sync ruff check <바꾼 파일.py>   # 린트: 바꾼 파일만 (기존 코드는 아직 ruff 를 다 통과하지 못함)
# uv run 에는 항상 --no-sync 를 붙인다 (환경이 pyproject 기준으로 다시 맞춰져 pytest 가 지워지는 것 방지)
cd client  && npm run lint && npm run typecheck
```

## 작업 규칙
1. **테스트 먼저**: 실패하는 테스트를 `backend/spec/` 에 먼저 쓰고, 실패를 확인한 뒤 구현한다
2. API 쿼리 값은 `models.py` 의 `Literal` 타입(Category, Priority)으로 검증한다 → 잘못된 값은 422
3. 한 PR = 한 이슈. 관련 없는 리팩터링·포맷 변경을 섞지 않는다
4. 브랜치: `feat/<이슈번호>-<짧은-설명>`, 커밋: Conventional Commits (`feat(items): ...`)
5. PR 은 **draft** 로 만들고, 본문에 `Closes #<번호>` 와 **Verification**(실행한 명령과 결과)을 넣는다
6. `.env` 는 읽지도 커밋하지도 않는다. 비밀 값은 `.env.example` 에 이름만 적는다
7. 머지는 사람이 한다. `git push --force`, `gh pr merge` 를 하지 않는다
