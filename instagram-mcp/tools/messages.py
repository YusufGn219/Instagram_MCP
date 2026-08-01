import os
from graph import get, post

CONVERSATION_FIELDS = "id,participants,updated_time,message_count"
MESSAGE_FIELDS = "id,message,from,to,created_time"


async def get_conversations(limit: int = 10) -> dict:
    """
    Get Instagram Direct Message conversations for the account.
    Only conversations with users who have previously messaged the account are accessible.
    """
    user_id = os.environ.get("INSTAGRAM_USER_ID", "")
    if not user_id:
        return {"error": "INSTAGRAM_USER_ID is not set"}
    try:
        data = await get(
            f"/{user_id}/conversations",
            {"platform": "instagram", "fields": CONVERSATION_FIELDS, "limit": limit},
        )
        return data
    except Exception as e:
        return {"error": f"Failed to fetch conversations: {e}"}


async def get_messages(conversation_id: str, limit: int = 20) -> dict:
    """Get messages within a specific conversation thread."""
    try:
        data = await get(
            f"/{conversation_id}/messages",
            {"fields": MESSAGE_FIELDS, "limit": limit},
        )
        return data
    except Exception as e:
        return {"error": f"Failed to fetch messages for conversation {conversation_id}: {e}"}


async def send_message(recipient_id: str, message: str) -> dict:
    """
    Send a Direct Message to an Instagram user.

    IMPORTANT RESTRICTION: This only works for users who have already sent a message
    to your account (i.e., an existing conversation exists). You cannot initiate a
    new conversation with a user who has never messaged you — the Instagram API does
    not allow cold outreach via the Messaging API.
    """
    user_id = os.environ.get("INSTAGRAM_USER_ID", "")
    if not user_id:
        return {"error": "INSTAGRAM_USER_ID is not set"}
    try:
        result = await post(
            f"/{user_id}/messages",
            data={
                "recipient": {"id": recipient_id},
                "message": {"text": message},
            },
        )
        return result
    except Exception as e:
        return {"error": f"Failed to send message to {recipient_id}: {e}"}
