from tools import insights


async def test_get_account_insights_missing_user_id(monkeypatch):
    monkeypatch.delenv("INSTAGRAM_USER_ID", raising=False)
    result = await insights.get_account_insights()
    assert "error" in result


async def test_get_account_insights_success(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")

    async def fake_get(endpoint, params=None):
        assert endpoint == "/999/insights"
        assert params["period"] == "week"
        assert params["since"] == "2026-01-01"
        return {"data": []}

    monkeypatch.setattr(insights, "get", fake_get)
    result = await insights.get_account_insights(period="week", since="2026-01-01")
    assert result == {"data": []}


async def test_get_media_insights_picks_video_metrics(monkeypatch):
    seen = {}

    async def fake_get(endpoint, params=None):
        seen["metric"] = params["metric"]
        return {"data": []}

    monkeypatch.setattr(insights, "get", fake_get)
    await insights.get_media_insights("m1", media_type="REELS")
    assert "plays" in seen["metric"]


async def test_get_media_insights_picks_image_metrics(monkeypatch):
    seen = {}

    async def fake_get(endpoint, params=None):
        seen["metric"] = params["metric"]
        return {"data": []}

    monkeypatch.setattr(insights, "get", fake_get)
    await insights.get_media_insights("m1", media_type="IMAGE")
    assert "plays" not in seen["metric"]


async def test_get_follower_demographics_rejects_invalid_breakdown(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")
    result = await insights.get_follower_demographics(breakdown="planet")
    assert "error" in result


async def test_get_follower_demographics_success(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_USER_ID", "999")

    async def fake_get(endpoint, params=None):
        assert params["breakdown"] == "country"
        return {"data": []}

    monkeypatch.setattr(insights, "get", fake_get)
    result = await insights.get_follower_demographics(breakdown="country")
    assert result == {"data": []}
