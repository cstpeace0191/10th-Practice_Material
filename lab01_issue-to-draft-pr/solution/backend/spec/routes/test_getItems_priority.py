"""이슈 #21: GET /api/items priority 필터 (Lab 1 참고 해답 테스트)

구현 전에는 두 테스트 모두 실패해야 한다 (2 failed).
"""
import os

import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport

from src.main import app
from src.persistence import sqlite as db

LOCATION = os.getenv("SQLITE_DB_LOCATION", "/etc/todos/todo.db")


def _item(item_id: str, name: str, priority):
    return {
        "id": item_id,
        "name": name,
        "completed": False,
        "category": "work",
        "priority": priority,
        "registered": False,
        "due_date": None,
        "due_time": None,
    }


@pytest_asyncio.fixture
async def fresh_db():
    await db.teardown()
    if os.path.exists(LOCATION):
        os.unlink(LOCATION)
    yield
    await db.teardown()
    if os.path.exists(LOCATION):
        os.unlink(LOCATION)


@pytest.mark.asyncio
async def test_api_passes_priority_filter_and_rejects_unknown_value():
    """priority 쿼리를 persistence 로 넘기고, 허용되지 않은 값은 422."""
    with patch("src.persistence.get_items", new_callable=AsyncMock, return_value=[]) as mock_get:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            ok = await ac.get("/api/items", params={"priority": "high"})
            bad = await ac.get("/api/items", params={"priority": "urgent"})

    assert ok.status_code == 200
    assert mock_get.call_args.kwargs.get("priority") == "high"
    assert bad.status_code == 422
    assert mock_get.call_count == 1  # 422 요청은 DB 까지 가지 않는다


@pytest.mark.asyncio
async def test_sqlite_filters_by_priority(fresh_db):
    """SQLite 저장소가 priority 로 실제로 걸러낸다 (다른 필터와 AND)."""
    await db.init()
    await db.store_item(_item("1", "A high", "high"))
    await db.store_item(_item("2", "B low", "low"))
    await db.store_item(_item("3", "C none", None))

    high = await db.get_items(priority="high")
    high_with_q = await db.get_items(search="B", priority="high")
    everything = await db.get_items()

    assert [i["id"] for i in high] == ["1"]
    assert high_with_q == []
    assert len(everything) == 3
