import json

import server
from tools import media


async def _text(result):
    return json.loads(result[0].text)


async def test_call_tool_routes_get_media(monkeypatch):
    async def fake_get_media(limit=10):
        assert limit == 7
        return {"data": []}

    monkeypatch.setattr(media, "get_media", fake_get_media)
    result = await server.call_tool("get_media", {"limit": 7})
    assert await _text(result) == {"data": []}


async def test_call_tool_unknown_tool():
    result = await server.call_tool("nonexistent_tool", {})
    payload = await _text(result)
    assert "Unknown tool" in payload["error"]


async def test_call_tool_skips_refresh_check_for_check_token(monkeypatch):
    called = []

    async def fake_ensure_token_fresh():
        called.append(True)
        return "tok"

    monkeypatch.setattr(server.auth, "ensure_token_fresh", fake_ensure_token_fresh)
    await server.call_tool("check_token", {})
    assert called == []


async def test_call_tool_triggers_refresh_check_for_other_tools(monkeypatch):
    called = []

    async def fake_ensure_token_fresh():
        called.append(True)
        return "tok"

    async def fake_get_media(limit=10):
        return {"data": []}

    monkeypatch.setattr(server.auth, "ensure_token_fresh", fake_ensure_token_fresh)
    monkeypatch.setattr(media, "get_media", fake_get_media)
    await server.call_tool("get_media", {"limit": 1})
    assert called == [True]


async def test_call_tool_refresh_check_failure_does_not_block_other_tools(monkeypatch):
    async def failing_refresh():
        raise RuntimeError("refresh endpoint down")

    async def fake_get_media(limit=10):
        return {"data": ["ok"]}

    monkeypatch.setattr(server.auth, "ensure_token_fresh", failing_refresh)
    monkeypatch.setattr(media, "get_media", fake_get_media)
    result = await server.call_tool("get_media", {"limit": 1})
    assert await _text(result) == {"data": ["ok"]}


async def test_call_tool_refresh_token_reports_error(monkeypatch):
    async def failing_refresh():
        raise RuntimeError("nope")

    monkeypatch.setattr(server.auth, "ensure_token_fresh", failing_refresh)
    result = await server.call_tool("refresh_token", {})
    payload = await _text(result)
    assert "error" in payload
