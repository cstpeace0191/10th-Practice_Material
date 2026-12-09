# Sprint PR 리포트 — 주체별 병합률 · 리뷰 부담

- 생성: 2026-12-05 21:58 UTC  |  대상 PR: 10건
- **병합률** = merged / (merged + closed) — 아직 열린 PR 은 분모에서 뺀다
- **수정 요청** = 리뷰 상태가 CHANGES_REQUESTED 인 횟수 (사람이 떠안은 리뷰 부담)

## 주체별 요약

| 주체 | PR | merged | closed | open | 병합률 | 첫 리뷰까지(h, 중앙값) | 머지까지(h, 중앙값) | 수정 요청 | PR당 수정 요청 | 사람 리뷰 없이 머지 |
|------|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| claude | 4 | 4 | 0 | 0 | 100% | 0.7 | 4.2 | 1 | 0.25 | 0 |
| codex | 1 | 0 | 0 | 1 | - | 3.0 | - | 1 | 1.00 | 0 |
| copilot | 3 | 1 | 1 | 1 | 50% | 2.1 | 1.0 | 2 | 0.67 | 0 |
| antigravity | 1 | 0 | 1 | 0 | 0% | 4.0 | - | 1 | 1.00 | 0 |
| human | 1 | 1 | 0 | 0 | 100% | - | 0.3 | 0 | 0.00 | 1 |

## PR 상세

| # | 주체 | 상태 | 브랜치 | 첫 리뷰(h) | 수정 요청 | 머지까지(h) |
|---:|------|------|--------|---:|---:|---:|
| 23 | claude | merged | `feat/21-priority-filter` | 0.2 | 0 | 4.5 |
| 24 | claude | merged | `claude/issue-22` | 1.0 | 1 | 7.0 |
| 25 | copilot | closed | `copilot/fix-33` | 3.5 | 2 | - |
| 26 | claude | merged | `feat/33-claude` | 0.3 | 0 | 4.0 |
| 27 | antigravity | closed | `feat/33-antigravity` | 4.0 | 1 | - |
| 28 | copilot | merged | `copilot/update-readme` | 0.7 | 0 | 1.0 |
| 29 | codex | open | `codex/refactor-persistence` | 3.0 | 1 | - |
| 30 | human | merged | `fix/greeting-typo` | - | 0 | 0.3 |
| 31 | claude | merged | `claude/issue-31` | 1.5 | 0 | 2.0 |
| 32 | copilot | open | `copilot/fix-32` | - | 0 | - |

## 해석 시 주의

- 병합률만 보지 말고 **수정 요청 수**와 **리뷰 시간**을 함께 본다 (리뷰 부담이 큰 PR 은 병합돼도 비용이 크다)
- 이슈 크기가 주체마다 다르면 비교가 왜곡된다 — size:* 라벨이 비슷한 PR 끼리 비교한다
- '사람 리뷰 없이 머지' 가 0 이 아니면 게이트(CODEOWNERS · 브랜치 보호)를 점검한다
- 결정된 PR 이 5건 미만인 주체(claude, codex, copilot, antigravity, human)는 표본이 작아 병합률을 일반화하기 어렵다

## 회고 → 규칙 파일 PR

- 수정 요청이 반복된 이유 Top 3:
- AGENTS.md 에 추가할 규칙:
- 다음 스프린트에서 바꿀 배정 기준:

