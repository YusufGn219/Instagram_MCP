from tools import comments


async def test_get_comments(monkeypatch):
    async def fake_get(endpoint, params=None):
        assert endpoint == "/m1/comments"
        assert params["limit"] == 20
        return {"data": []}

    monkeypatch.setattr(comments, "get", fake_get)
    result = await comments.get_comments("m1")
    assert result == {"data": []}


async def test_reply_to_comment(monkeypatch):
    async def fake_post(endpoint, params=None, data=None):
        assert endpoint == "/c1/replies"
        assert params == {"message": "thanks!"}
        return {"id": "r1"}

    monkeypatch.setattr(comments, "post", fake_post)
    result = await comments.reply_to_comment("c1", "thanks!")
    assert result == {"id": "r1"}


async def test_hide_comment(monkeypatch):
    async def fake_post(endpoint, params=None, data=None):
        assert endpoint == "/c1"
        assert params == {"hide": "true"}
        return {"success": True}

    monkeypatch.setattr(comments, "post", fake_post)
    result = await comments.hide_comment("c1", hide=True)
    assert result == {"success": True}


async def test_delete_comment(monkeypatch):
    async def fake_delete(endpoint, params=None):
        assert endpoint == "/c1"
        return {"success": True}

    monkeypatch.setattr(comments, "delete", fake_delete)
    result = await comments.delete_comment("c1")
    assert result == {"success": True}


async def test_add_comment_wraps_errors(monkeypatch):
    async def failing_post(endpoint, params=None, data=None):
        raise RuntimeError("boom")

    monkeypatch.setattr(comments, "post", failing_post)
    result = await comments.add_comment("m1", "hello")
    assert "error" in result
