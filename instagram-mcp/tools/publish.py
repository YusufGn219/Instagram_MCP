import asyncio
import os
from graph import get, post

POLL_INTERVAL = 5  # seconds between container status checks
POLL_TIMEOUT = 120  # max seconds to wait for container to finish


async def _wait_for_container(container_id: str) -> bool:
    """Poll container status until FINISHED or timeout. Returns True on success."""
    elapsed = 0
    while elapsed < POLL_TIMEOUT:
        await asyncio.sleep(POLL_INTERVAL)
        elapsed += POLL_INTERVAL
        try:
            data = await get(f"/{container_id}", {"fields": "status_code"})
            status = data.get("status_code", "")
            if status == "FINISHED":
                return True
            if status == "ERROR":
                return False
        except Exception:
            pass
    return False


async def publish_photo(image_url: str, caption: str = "") -> dict:
    """
    Publish a photo to the Instagram feed.
    image_url must be a publicly accessible URL (JPEG recommended).
    """
    user_id = os.environ.get("INSTAGRAM_USER_ID", "")
    if not user_id:
        return {"error": "INSTAGRAM_USER_ID is not set"}
    try:
        container = await post(
            f"/{user_id}/media",
            params={"image_url": image_url, "caption": caption},
        )
        container_id = container.get("id")
        if not container_id:
            return {"error": f"Failed to create photo container: {container}"}

        ready = await _wait_for_container(container_id)
        if not ready:
            return {"error": f"Container {container_id} did not reach FINISHED status in time"}

        result = await post(f"/{user_id}/media_publish", params={"creation_id": container_id})
        return result
    except Exception as e:
        return {"error": f"Failed to publish photo: {e}"}


async def publish_video(video_url: str, caption: str = "", thumb_offset: int = 0) -> dict:
    """
    Publish a video (Reel) to the Instagram feed.
    video_url must be a publicly accessible URL (MP4/MOV).
    thumb_offset is the millisecond offset for the cover thumbnail.
    """
    user_id = os.environ.get("INSTAGRAM_USER_ID", "")
    if not user_id:
        return {"error": "INSTAGRAM_USER_ID is not set"}
    try:
        params = {
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "thumb_offset": str(thumb_offset),
        }
        container = await post(f"/{user_id}/media", params=params)
        container_id = container.get("id")
        if not container_id:
            return {"error": f"Failed to create video container: {container}"}

        ready = await _wait_for_container(container_id)
        if not ready:
            return {"error": f"Container {container_id} did not reach FINISHED status in time"}

        result = await post(f"/{user_id}/media_publish", params={"creation_id": container_id})
        return result
    except Exception as e:
        return {"error": f"Failed to publish video: {e}"}


async def publish_story_photo(image_url: str) -> dict:
    """
    Publish a photo as an Instagram Story.
    image_url must be a publicly accessible URL.
    """
    user_id = os.environ.get("INSTAGRAM_USER_ID", "")
    if not user_id:
        return {"error": "INSTAGRAM_USER_ID is not set"}
    try:
        container = await post(
            f"/{user_id}/media",
            params={"image_url": image_url, "media_type": "STORIES"},
        )
        container_id = container.get("id")
        if not container_id:
            return {"error": f"Failed to create story container: {container}"}

        ready = await _wait_for_container(container_id)
        if not ready:
            return {"error": f"Container {container_id} did not reach FINISHED status in time"}

        result = await post(f"/{user_id}/media_publish", params={"creation_id": container_id})
        return result
    except Exception as e:
        return {"error": f"Failed to publish story photo: {e}"}
