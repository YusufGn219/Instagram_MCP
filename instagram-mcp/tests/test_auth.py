import os
import time

import httpx
import pytest
import respx

import auth


def test_seconds_until_expiry_none_when_unset(monkeypatch):
    monkeypatch.delenv("INSTAGRAM_TOKEN_EXPIRES_AT", raising=False)
    assert auth._seconds_until_expiry() is None


def test_seconds_until_expiry_computed(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_TOKEN_EXPIRES_AT", str(int(time.time()) + 100))
    seconds = auth._seconds_until_expiry()
    assert 90 <= seconds <= 100


def test_check_token_unknown(monkeypatch):
    monkeypatch.delenv("INSTAGRAM_TOKEN_EXPIRES_AT", raising=False)
    assert auth.check_token()["status"] == "unknown"


def test_check_token_expired(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_TOKEN_EXPIRES_AT", str(int(time.time()) - 10))
    assert auth.check_token()["status"] == "expired"


def test_check_token_valid(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_TOKEN_EXPIRES_AT", str(int(time.time()) + 20 * 86400))
    result = auth.check_token()
    assert result["status"] == "valid"
    assert result["expires_in_days"] in (19, 20)


async def test_ensure_token_fresh_skips_refresh_when_far_from_expiry(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_TOKEN", "current-token")
    monkeypatch.setenv("INSTAGRAM_TOKEN_EXPIRES_AT", str(int(time.time()) + 20 * 86400))
    with respx.mock:
        # No routes registered: any HTTP call would raise, proving refresh was skipped.
        token = await auth.ensure_token_fresh()
    assert token == "current-token"


async def test_ensure_token_fresh_refreshes_when_near_expiry(monkeypatch, tmp_path):
    monkeypatch.setenv("INSTAGRAM_TOKEN", "old-token")
    monkeypatch.setenv("INSTAGRAM_TOKEN_EXPIRES_AT", str(int(time.time()) + 5 * 86400))
    fake_env = tmp_path / ".env"
    fake_env.write_text("INSTAGRAM_TOKEN=old-token\n")
    monkeypatch.setattr(auth, "ENV_PATH", fake_env)

    with respx.mock:
        route = respx.get("https://graph.instagram.com/v21.0/refresh_access_token").mock(
            return_value=httpx.Response(200, json={"access_token": "new-token", "expires_in": 5_000_000})
        )
        token = await auth.ensure_token_fresh()

    assert token == "new-token"
    assert os.environ["INSTAGRAM_TOKEN"] == "new-token"
    assert os.environ["INSTAGRAM_TOKEN_EXPIRES_AT"]
    assert "new-token" in fake_env.read_text()

    # The correct refresh grant type is used and no client_secret is required.
    sent_params = route.calls[0].request.url.params
    assert sent_params["grant_type"] == "ig_refresh_token"
    assert "client_secret" not in sent_params


async def test_ensure_token_fresh_raises_on_api_error(monkeypatch, tmp_path):
    monkeypatch.setenv("INSTAGRAM_TOKEN", "old-token")
    monkeypatch.setenv("INSTAGRAM_TOKEN_EXPIRES_AT", str(int(time.time()) + 5 * 86400))
    fake_env = tmp_path / ".env"
    fake_env.write_text("INSTAGRAM_TOKEN=old-token\n")
    monkeypatch.setattr(auth, "ENV_PATH", fake_env)

    with respx.mock:
        respx.get("https://graph.instagram.com/v21.0/refresh_access_token").mock(
            return_value=httpx.Response(400, json={"error": {"message": "Session key invalid"}})
        )
        with pytest.raises(httpx.HTTPStatusError):
            await auth.ensure_token_fresh()

    # A failed refresh must not silently keep the stale token as if nothing happened.
    assert "new-token" not in fake_env.read_text()


async def test_ensure_token_fresh_requires_token(monkeypatch):
    monkeypatch.delenv("INSTAGRAM_TOKEN", raising=False)
    with pytest.raises(RuntimeError):
        await auth.ensure_token_fresh()
