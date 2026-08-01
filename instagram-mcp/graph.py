import httpx
import os

BASE_URL = "https://graph.instagram.com/v21.0"


def _token() -> str:
    token = os.environ.get("INSTAGRAM_TOKEN", "")
    if not token:
        raise RuntimeError("INSTAGRAM_TOKEN is not set in environment")
    return token


def _raise(r: httpx.Response) -> None:
    if r.is_error:
        try:
            detail = r.json()
        except Exception:
            detail = r.text
        raise RuntimeError(f"HTTP {r.status_code}: {detail}")


async def get(endpoint: str, params: dict | None = None) -> dict:
    p = {"access_token": _token()}
    if params:
        p.update(params)
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{BASE_URL}{endpoint}", params=p, timeout=30)
    _raise(r)
    return r.json()


async def post(endpoint: str, params: dict | None = None, data: dict | None = None) -> dict:
    p = {"access_token": _token()}
    if params:
        p.update(params)
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{BASE_URL}{endpoint}", params=p, json=data or {}, timeout=30)
    _raise(r)
    return r.json()


async def delete(endpoint: str, params: dict | None = None) -> dict:
    p = {"access_token": _token()}
    if params:
        p.update(params)
    async with httpx.AsyncClient() as client:
        r = await client.delete(f"{BASE_URL}{endpoint}", params=p, timeout=30)
    _raise(r)
    return r.json()
