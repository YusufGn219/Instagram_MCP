import os
from graph import get, post, delete

COMMENT_FIELDS = "id,text,timestamp,username,like_count,hidden"


async def get_comments(media_id: str, limit: int = 20) -> dict:
    """Get comments on a specific media post."""
    try:
        data = await get(f"/{media_id}/comments", {"fields": COMMENT_FIELDS, "limit": limit})
        return data
    except Exception as e:
        return {"error": f"Failed to fetch comments for media {media_id}: {e}"}


async def reply_to_comment(comment_id: str, message: str) -> dict:
    """Reply to a comment on a media post."""
    try:
        result = await post(f"/{comment_id}/replies", params={"message": message})
        return result
    except Exception as e:
        return {"error": f"Failed to reply to comment {comment_id}: {e}"}


async def hide_comment(comment_id: str, hide: bool = True) -> dict:
    """Hide or unhide a comment. hide=True to hide, hide=False to unhide."""
    try:
        result = await post(f"/{comment_id}", params={"hide": str(hide).lower()})
        return result
    except Exception as e:
        return {"error": f"Failed to {'hide' if hide else 'unhide'} comment {comment_id}: {e}"}


async def delete_comment(comment_id: str) -> dict:
    """Permanently delete a comment from a media post."""
    try:
        result = await delete(f"/{comment_id}")
        return result
    except Exception as e:
        return {"error": f"Failed to delete comment {comment_id}: {e}"}


async def add_comment(media_id: str, message: str) -> dict:
    """Add a comment to a media post as the authenticated account."""
    try:
        result = await post(f"/{media_id}/comments", params={"message": message})
        return result
    except Exception as e:
        return {"error": f"Failed to add comment to media {media_id}: {e}"}
