from tools import publish


async def test_publish_photo_missing_user_id(monkeypatch):
    monkeypatch.delenv("INSTAGRAM_USER_ID", raising=False)
    result = await publish.publish_photo("https://example.com/x.jpg")
    assert "error" in result


async def test_publish_photo_success(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")
    monkeypatch.setattr(publish, "POLL_INTERVAL", 0)

    calls = []

    async def fake_post(endpoint, params=None, data=None):
        calls.append(endpoint)
        if endpoint == "/999/media":
            return {"id": "container-1"}
        if endpoint == "/999/media_publish":
            assert params == {"creation_id": "container-1"}
            return {"id": "post-1"}
        raise AssertionError(f"unexpected endpoint {endpoint}")

    async def fake_get(endpoint, params=None):
        assert endpoint == "/container-1"
        return {"status_code": "FINISHED"}

    monkeypatch.setattr(publish, "post", fake_post)
    monkeypatch.setattr(publish, "get", fake_get)

    result = await publish.publish_photo("https://example.com/photo.jpg", caption="hi")
    assert result == {"id": "post-1"}
    assert calls == ["/999/media", "/999/media_publish"]


async def test_publish_photo_container_never_finishes(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")
    monkeypatch.setattr(publish, "POLL_INTERVAL", 0)
    monkeypatch.setattr(publish, "POLL_TIMEOUT", 0)

    async def fake_post(endpoint, params=None, data=None):
        return {"id": "container-1"}

    monkeypatch.setattr(publish, "post", fake_post)
    result = await publish.publish_photo("https://example.com/photo.jpg")
    assert "error" in result


async def test_publish_video_uses_reels_media_type(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")
    monkeypatch.setattr(publish, "POLL_INTERVAL", 0)

    async def fake_post(endpoint, params=None, data=None):
        if endpoint == "/999/media":
            assert params["media_type"] == "REELS"
            assert params["thumb_offset"] == "1500"
            return {"id": "container-2"}
        return {"id": "post-2"}

    async def fake_get(endpoint, params=None):
        return {"status_code": "FINISHED"}

    monkeypatch.setattr(publish, "post", fake_post)
    monkeypatch.setattr(publish, "get", fake_get)

    result = await publish.publish_video("https://example.com/v.mp4", thumb_offset=1500)
    assert result == {"id": "post-2"}


async def test_publish_story_photo_sets_stories_media_type(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")
    monkeypatch.setattr(publish, "POLL_INTERVAL", 0)

    async def fake_post(endpoint, params=None, data=None):
        if endpoint == "/999/media":
            assert params["media_type"] == "STORIES"
            return {"id": "container-3"}
        return {"id": "post-3"}

    async def fake_get(endpoint, params=None):
        return {"status_code": "FINISHED"}

    monkeypatch.setattr(publish, "post", fake_post)
    monkeypatch.setattr(publish, "get", fake_get)

    result = await publish.publish_story_photo("https://example.com/s.jpg")
    assert result == {"id": "post-3"}
