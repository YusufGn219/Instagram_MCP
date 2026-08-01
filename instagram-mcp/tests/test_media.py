import pytest

from tools import media


async def test_get_media_missing_user_id(monkeypatch):
    monkeypatch.delenv("INSTAGRAM_USER_ID", raising=False)
    result = await media.get_media()
    assert "error" in result


async def test_get_media_success(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")

    async def fake_get(endpoint, params=None):
        assert endpoint == "/999/media"
        assert params["limit"] == 5
        return {"data": [{"id": "m1"}]}

    monkeypatch.setattr(media, "get", fake_get)
    result = await media.get_media(limit=5)
    assert result == {"data": [{"id": "m1"}]}


async def test_get_media_wraps_errors(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")

    async def failing_get(endpoint, params=None):
        raise RuntimeError("boom")

    monkeypatch.setattr(media, "get", failing_get)
    result = await media.get_media()
    assert "error" in result


async def test_get_media_detail(monkeypatch):
    async def fake_get(endpoint, params=None):
        assert endpoint == "/m1"
        return {"id": "m1"}

    monkeypatch.setattr(media, "get", fake_get)
    result = await media.get_media_detail("m1")
    assert result == {"id": "m1"}
