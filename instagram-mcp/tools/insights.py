import os
from graph import get

ACCOUNT_METRICS = "follower_count,reach,impressions,profile_views,website_clicks"
MEDIA_METRICS_IMAGE = "impressions,reach,likes,comments,shares,saved,total_interactions"
MEDIA_METRICS_VIDEO = "impressions,reach,likes,comments,shares,saved,total_interactions,plays"


async def get_account_insights(period: str = "day", since: str = "", until: str = "") -> dict:
    """
    Get account-level insights (impressions, reach, profile views, etc.).
    period: 'day', 'week', or 'month'.
    since/until: optional Unix timestamps or YYYY-MM-DD strings to filter date range.
    """
    user_id = os.environ.get("INSTAGRAM_USER_ID", "")
    if not user_id:
        return {"error": "INSTAGRAM_USER_ID is not set"}
    params: dict = {
        "metric": ACCOUNT_METRICS,
        "period": period,
    }
    if since:
        params["since"] = since
    if until:
        params["until"] = until
    try:
        data = await get(f"/{user_id}/insights", params)
        return data
    except Exception as e:
        return {"error": f"Failed to fetch account insights: {e}"}


async def get_media_insights(media_id: str, media_type: str = "IMAGE") -> dict:
    """
    Get insights for a specific media post.
    media_type: 'IMAGE', 'VIDEO', or 'REELS' — determines which metrics are requested.
    """
    metrics = MEDIA_METRICS_VIDEO if media_type.upper() in ("VIDEO", "REELS") else MEDIA_METRICS_IMAGE
    try:
        data = await get(f"/{media_id}/insights", {"metric": metrics})
        return data
    except Exception as e:
        return {"error": f"Failed to fetch media insights for {media_id}: {e}"}


async def get_follower_demographics(breakdown: str = "age") -> dict:
    """
    Get follower demographic breakdown.
    breakdown options: 'age', 'city', 'country', 'gender'.
    """
    user_id = os.environ.get("INSTAGRAM_USER_ID", "")
    if not user_id:
        return {"error": "INSTAGRAM_USER_ID is not set"}
    valid = {"age", "city", "country", "gender"}
    if breakdown not in valid:
        return {"error": f"Invalid breakdown '{breakdown}'. Choose from: {', '.join(valid)}"}
    try:
        data = await get(
            f"/{user_id}/insights",
            {"metric": "follower_demographics", "period": "lifetime", "breakdown": breakdown},
        )
        return data
    except Exception as e:
        return {"error": f"Failed to fetch follower demographics: {e}"}
