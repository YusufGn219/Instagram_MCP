import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Load .env before any tool imports so credentials are available
load_dotenv(Path(__file__).parent / ".env")

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

import auth
from tools import media, publish, comments, insights, messages

app = Server("instagram-mcp")


# ── Tool registry ──────────────────────────────────────────────────────────────

@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        # auth
        Tool(
            name="check_token",
            description="Check the current Instagram access token status (validity and days until expiry).",
            inputSchema={"type": "object", "properties": {}},
        ),
        Tool(
            name="refresh_token",
            description="Refresh the Instagram long-lived token if it expires within 10 days and save it to .env.",
            inputSchema={"type": "object", "properties": {}},
        ),
        # media
        Tool(
            name="get_media",
            description="List recent media posts (photos/videos/reels) for the authenticated Instagram account.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "description": "Number of posts to return (default 10, max 100)", "default": 10},
                },
            },
        ),
        Tool(
            name="get_media_detail",
            description="Get detailed information about a specific Instagram media post by its ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "media_id": {"type": "string", "description": "The Instagram media ID"},
                },
                "required": ["media_id"],
            },
        ),
        # publish
        Tool(
            name="publish_photo",
            description="Publish a photo to the Instagram feed. The image_url must be a publicly accessible URL (JPEG recommended). Waits for container processing to complete before publishing.",
            inputSchema={
                "type": "object",
                "properties": {
                    "image_url": {"type": "string", "description": "Publicly accessible URL of the image"},
                    "caption": {"type": "string", "description": "Caption for the post", "default": ""},
                },
                "required": ["image_url"],
            },
        ),
        Tool(
            name="publish_video",
            description="Publish a video (Reel) to the Instagram feed. The video_url must be a publicly accessible MP4/MOV URL. Waits for container processing before publishing.",
            inputSchema={
                "type": "object",
                "properties": {
                    "video_url": {"type": "string", "description": "Publicly accessible URL of the video"},
                    "caption": {"type": "string", "description": "Caption for the post", "default": ""},
                    "thumb_offset": {"type": "integer", "description": "Millisecond offset for cover thumbnail", "default": 0},
                },
                "required": ["video_url"],
            },
        ),
        Tool(
            name="publish_story_photo",
            description="Publish a photo as an Instagram Story. The image_url must be a publicly accessible URL.",
            inputSchema={
                "type": "object",
                "properties": {
                    "image_url": {"type": "string", "description": "Publicly accessible URL of the story image"},
                },
                "required": ["image_url"],
            },
        ),
        # comments
        Tool(
            name="get_comments",
            description="Get comments on a specific Instagram media post.",
            inputSchema={
                "type": "object",
                "properties": {
                    "media_id": {"type": "string", "description": "The Instagram media ID"},
                    "limit": {"type": "integer", "description": "Number of comments to return (default 20)", "default": 20},
                },
                "required": ["media_id"],
            },
        ),
        Tool(
            name="reply_to_comment",
            description="Reply to a comment on an Instagram media post.",
            inputSchema={
                "type": "object",
                "properties": {
                    "comment_id": {"type": "string", "description": "The comment ID to reply to"},
                    "message": {"type": "string", "description": "The reply text"},
                },
                "required": ["comment_id", "message"],
            },
        ),
        Tool(
            name="hide_comment",
            description="Hide or unhide a comment on a media post.",
            inputSchema={
                "type": "object",
                "properties": {
                    "comment_id": {"type": "string", "description": "The comment ID"},
                    "hide": {"type": "boolean", "description": "true to hide, false to unhide", "default": True},
                },
                "required": ["comment_id"],
            },
        ),
        Tool(
            name="delete_comment",
            description="Permanently delete a comment from an Instagram media post.",
            inputSchema={
                "type": "object",
                "properties": {
                    "comment_id": {"type": "string", "description": "The comment ID to delete"},
                },
                "required": ["comment_id"],
            },
        ),
        Tool(
            name="add_comment",
            description="Add a comment to an Instagram media post as the authenticated account.",
            inputSchema={
                "type": "object",
                "properties": {
                    "media_id": {"type": "string", "description": "The Instagram media ID"},
                    "message": {"type": "string", "description": "The comment text"},
                },
                "required": ["media_id", "message"],
            },
        ),
        # insights
        Tool(
            name="get_account_insights",
            description="Get account-level insights (impressions, reach, profile views, follower count, website clicks).",
            inputSchema={
                "type": "object",
                "properties": {
                    "period": {"type": "string", "enum": ["day", "week", "month"], "description": "Aggregation period", "default": "day"},
                    "since": {"type": "string", "description": "Start date as Unix timestamp or YYYY-MM-DD (optional)"},
                    "until": {"type": "string", "description": "End date as Unix timestamp or YYYY-MM-DD (optional)"},
                },
            },
        ),
        Tool(
            name="get_media_insights",
            description="Get insights (impressions, reach, likes, comments, shares, saves) for a specific media post.",
            inputSchema={
                "type": "object",
                "properties": {
                    "media_id": {"type": "string", "description": "The Instagram media ID"},
                    "media_type": {"type": "string", "enum": ["IMAGE", "VIDEO", "REELS"], "description": "Media type (affects which metrics are available)", "default": "IMAGE"},
                },
                "required": ["media_id"],
            },
        ),
        Tool(
            name="get_follower_demographics",
            description="Get follower demographic breakdown by age, city, country, or gender.",
            inputSchema={
                "type": "object",
                "properties": {
                    "breakdown": {"type": "string", "enum": ["age", "city", "country", "gender"], "description": "Demographic dimension to break down by", "default": "age"},
                },
            },
        ),
        # messages
        Tool(
            name="get_conversations",
            description="Get Instagram Direct Message conversation threads for the account.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "description": "Number of conversations to return (default 10)", "default": 10},
                },
            },
        ),
        Tool(
            name="get_messages",
            description="Get messages within a specific DM conversation thread.",
            inputSchema={
                "type": "object",
                "properties": {
                    "conversation_id": {"type": "string", "description": "The conversation ID"},
                    "limit": {"type": "integer", "description": "Number of messages to return (default 20)", "default": 20},
                },
                "required": ["conversation_id"],
            },
        ),
        Tool(
            name="send_message",
            description=(
                "Send a Direct Message to an Instagram user. "
                "RESTRICTION: Only works for users who have already sent a message to your account. "
                "You cannot initiate a conversation with someone who has never messaged you — "
                "the Instagram Messaging API does not allow cold outreach."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "recipient_id": {"type": "string", "description": "Instagram user ID of the recipient"},
                    "message": {"type": "string", "description": "Message text to send"},
                },
                "required": ["recipient_id", "message"],
            },
        ),
    ]


# ── Tool dispatcher ────────────────────────────────────────────────────────────

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    import json

    # Opportunistically refresh the token before any API-hitting tool call so
    # the server stays authenticated without needing an external scheduler.
    if name not in ("check_token", "refresh_token"):
        try:
            await auth.ensure_token_fresh()
        except Exception as e:
            print(f"[instagram-mcp] token refresh check failed: {e}", file=sys.stderr)

    result: dict

    match name:
        # auth
        case "check_token":
            result = auth.check_token()
        case "refresh_token":
            try:
                token = await auth.ensure_token_fresh()
                result = {"token_refreshed": bool(token), "status": auth.check_token()}
            except Exception as e:
                result = {"error": f"Token refresh failed: {e}"}

        # media
        case "get_media":
            result = await media.get_media(limit=arguments.get("limit", 10))
        case "get_media_detail":
            result = await media.get_media_detail(arguments["media_id"])

        # publish
        case "publish_photo":
            result = await publish.publish_photo(
                image_url=arguments["image_url"],
                caption=arguments.get("caption", ""),
            )
        case "publish_video":
            result = await publish.publish_video(
                video_url=arguments["video_url"],
                caption=arguments.get("caption", ""),
                thumb_offset=arguments.get("thumb_offset", 0),
            )
        case "publish_story_photo":
            result = await publish.publish_story_photo(image_url=arguments["image_url"])

        # comments
        case "get_comments":
            result = await comments.get_comments(
                media_id=arguments["media_id"],
                limit=arguments.get("limit", 20),
            )
        case "reply_to_comment":
            result = await comments.reply_to_comment(
                comment_id=arguments["comment_id"],
                message=arguments["message"],
            )
        case "hide_comment":
            result = await comments.hide_comment(
                comment_id=arguments["comment_id"],
                hide=arguments.get("hide", True),
            )
        case "delete_comment":
            result = await comments.delete_comment(comment_id=arguments["comment_id"])
        case "add_comment":
            result = await comments.add_comment(
                media_id=arguments["media_id"],
                message=arguments["message"],
            )

        # insights
        case "get_account_insights":
            result = await insights.get_account_insights(
                period=arguments.get("period", "day"),
                since=arguments.get("since", ""),
                until=arguments.get("until", ""),
            )
        case "get_media_insights":
            result = await insights.get_media_insights(
                media_id=arguments["media_id"],
                media_type=arguments.get("media_type", "IMAGE"),
            )
        case "get_follower_demographics":
            result = await insights.get_follower_demographics(
                breakdown=arguments.get("breakdown", "age")
            )

        # messages
        case "get_conversations":
            result = await messages.get_conversations(limit=arguments.get("limit", 10))
        case "get_messages":
            result = await messages.get_messages(
                conversation_id=arguments["conversation_id"],
                limit=arguments.get("limit", 20),
            )
        case "send_message":
            result = await messages.send_message(
                recipient_id=arguments["recipient_id"],
                message=arguments["message"],
            )

        case _:
            result = {"error": f"Unknown tool: {name}"}

    return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]


# ── Entry point ────────────────────────────────────────────────────────────────

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
