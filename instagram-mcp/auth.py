import os
import time
from pathlib import Path
import httpx
from dotenv import set_key

ENV_PATH = Path(__file__).parent / ".env"
BASE_URL = "https://graph.instagram.com/v21.0"


def _seconds_until_expiry() -> int | None:
    """Return seconds remaining on the current token, or None if unknown."""
    exp = os.environ.get("INSTAGRAM_TOKEN_EXPIRES_AT")
    if not exp:
        return None
    return int(exp) - int(time.time())


async def ensure_token_fresh() -> str:
    """Refresh the long-lived token if it expires within 10 days. Returns current token."""
    token = os.environ.get("INSTAGRAM_TOKEN", "")
    if not token:
        raise RuntimeError("INSTAGRAM_TOKEN is not set")

    seconds = _seconds_until_expiry()
    ten_days = 10 * 24 * 3600

    if seconds is not None and seconds > ten_days:
        return token

    # Refresh an already-long-lived token. Unlike ig_exchange_token (which
    # exchanges a short-lived OAuth token and requires client_secret), this
    # endpoint refreshes a long-lived token in place and needs no secret.
    async with httpx.AsyncClient() as client:
        r = await client.get(
            f"{BASE_URL}/refresh_access_token",
            params={
                "grant_type": "ig_refresh_token",
                "access_token": token,
            },
            timeout=30,
        )
    r.raise_for_status()
    data = r.json()
    new_token = data["access_token"]
    expires_in = data.get("expires_in", 0)
    expires_at = int(time.time()) + int(expires_in)

    # Persist to .env and update os.environ
    set_key(str(ENV_PATH), "INSTAGRAM_TOKEN", new_token)
    set_key(str(ENV_PATH), "INSTAGRAM_TOKEN_EXPIRES_AT", str(expires_at))
    os.environ["INSTAGRAM_TOKEN"] = new_token
    os.environ["INSTAGRAM_TOKEN_EXPIRES_AT"] = str(expires_at)

    return new_token


def check_token() -> dict:
    """Return token status info."""
    seconds = _seconds_until_expiry()
    if seconds is None:
        return {"status": "unknown", "message": "No expiry info stored. Set INSTAGRAM_TOKEN_EXPIRES_AT in .env."}
    days = seconds // 86400
    if seconds <= 0:
        return {"status": "expired", "message": "Token has expired. Generate a new long-lived token."}
    return {"status": "valid", "expires_in_days": days, "expires_in_seconds": seconds}
