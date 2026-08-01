import os
from graph import get

MEDIA_FIELDS = "id,caption,media_type,media_url,thumbnail_url,timestamp,like_count,comments_count,permalink"


async def get_media(limit: int = 10) -> dict:
    """List recent media posts for the authenticated Instagram account."""
    user_id = os.environ.get("INSTAGRAM_USER_ID", "")
    if not user_id:
        return {"error": "INSTAGRAM_USER_ID is not set"}
    try:
        data = await get(f"/{user_id}/media", {"fields": MEDIA_FIELDS, "limit": limit})
        return data
    except Exception as e:
        return {"error": f"Failed to fetch media list: {e}"}


async def get_media_detail(media_id: str) -> dict:
    """Get detailed information about a specific media post."""
    try:
        data = await get(f"/{media_id}", {"fields": MEDIA_FIELDS})
        return data
    except Exception as e:
        return {"error": f"Failed to fetch media detail for {media_id}: {e}"}
