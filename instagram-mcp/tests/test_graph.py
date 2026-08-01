import json

import httpx
import pytest
import respx

import graph


async def test_get_includes_access_token(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_TOKEN", "tok-123")
    with respx.mock:
        route = respx.get("https://graph.instagram.com/v21.0/me").mock(
            return_value=httpx.Response(200, json={"id": "1"})
        )
        result = await graph.get("/me", {"fields": "id"})
    assert result == {"id": "1"}
    sent_params = route.calls[0].request.url.params
    assert sent_params["access_token"] == "tok-123"
    assert sent_params["fields"] == "id"


async def test_get_raises_runtime_error_on_http_error(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_TOKEN", "tok-123")
    with respx.mock:
        respx.get("https://graph.instagram.com/v21.0/me").mock(
            return_value=httpx.Response(400, json={"error": "bad"})
        )
        with pytest.raises(RuntimeError):
            await graph.get("/me")


async def test_post_sends_json_body(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_TOKEN", "tok-123")
    with respx.mock:
        route = respx.post("https://graph.instagram.com/v21.0/123/messages").mock(
            return_value=httpx.Response(200, json={"id": "m1"})
        )
        result = await graph.post("/123/messages", data={"message": {"text": "hi"}})
    assert result == {"id": "m1"}
    assert json.loads(route.calls[0].request.content) == {"message": {"text": "hi"}}


async def test_delete(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_TOKEN", "tok-123")
    with respx.mock:
        respx.delete("https://graph.instagram.com/v21.0/c1").mock(
            return_value=httpx.Response(200, json={"success": True})
        )
        result = await graph.delete("/c1")
    assert result == {"success": True}


def test_token_missing_raises(monkeypatch):
    monkeypatch.delenv("INSTAGRAM_TOKEN", raising=False)
    with pytest.raises(RuntimeError):
        graph._token()
