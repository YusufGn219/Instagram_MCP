from tools import messages


async def test_get_conversations_missing_user_id(monkeypatch):
    monkeypatch.delenv("INSTAGRAM_USER_ID", raising=False)
    result = await messages.get_conversations()
    assert "error" in result


async def test_get_conversations_success(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")

    async def fake_get(endpoint, params=None):
        assert endpoint == "/999/conversations"
        assert params["platform"] == "instagram"
        return {"data": []}

    monkeypatch.setattr(messages, "get", fake_get)
    result = await messages.get_conversations()
    assert result == {"data": []}


async def test_get_messages(monkeypatch):
    async def fake_get(endpoint, params=None):
        assert endpoint == "/conv1/messages"
        return {"data": []}

    monkeypatch.setattr(messages, "get", fake_get)
    result = await messages.get_messages("conv1")
    assert result == {"data": []}


async def test_send_message(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")

    async def fake_post(endpoint, params=None, data=None):
        assert endpoint == "/999/messages"
        assert data == {"recipient": {"id": "u1"}, "message": {"text": "hi"}}
        return {"id": "msg1"}

    monkeypatch.setattr(messages, "post", fake_post)
    result = await messages.send_message("u1", "hi")
    assert result == {"id": "msg1"}


async def test_send_message_wraps_errors(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")

    async def failing_post(endpoint, params=None, data=None):
        raise RuntimeError("cold outreach not allowed")

    monkeypatch.setattr(messages, "post", failing_post)
    result = await messages.send_message("u1", "hi")
    assert "error" in result
