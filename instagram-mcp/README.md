# instagram-mcp

MCP server that wraps the Instagram Graph API (Instagram Login business flow) for a single Instagram professional account: media, publishing, comments, insights, and Direct Messages.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and fill in the values:
   ```
   INSTAGRAM_TOKEN=              # long-lived access token
   INSTAGRAM_USER_ID=            # Instagram-scoped user ID (from GET /me)
   INSTAGRAM_APP_SECRET=         # Meta app's Instagram App Secret (Instagram product > API setup with Instagram login)
   INSTAGRAM_TOKEN_EXPIRES_AT=   # Unix timestamp; leave blank on first run, the server fills it in on refresh
   ```
3. Run the server:
   ```
   python server.py
   ```
   It speaks MCP over stdio — point your MCP client (e.g. Claude Code / Claude Desktop config) at this command.

### Connecting an MCP client

Example entry for a Claude Desktop / Claude Code MCP config file:

```json
{
  "mcpServers": {
    "instagram-mcp": {
      "command": "python",
      "args": ["C:/path/to/instagram-mcp/server.py"]
    }
  }
}
```

The server loads `.env` itself on startup (`server.py`), so no credentials need to go in the client config.

### Typical usage flow

A normal session looks like:

1. `check_token` — confirm the token is valid before doing anything else.
2. `get_media` — list recent posts to find a `media_id`, or `publish_photo` / `publish_video` / `publish_story_photo` to post new content.
3. `get_comments` / `reply_to_comment` / `add_comment` — moderate or engage with comments on a post.
4. `get_account_insights` / `get_media_insights` / `get_follower_demographics` — pull analytics.
5. `get_conversations` → `get_messages` → `send_message` — read and reply to DMs (only to users who have already messaged the account first).

You don't need to call `refresh_token` manually in normal use — every tool call above opportunistically refreshes the token first if it's within 10 days of expiring (see "Token lifecycle" below).

### Getting the first token

In the Meta App Dashboard, under the app's **Instagram > API setup with Instagram login** page:
1. Assign the target Instagram account the **Instagram Tester** role (App roles > Roles), and accept the invite from the Instagram account's settings.
2. Under "1. Generate access tokens", click **Generate token** next to the account.
3. Put that token in `INSTAGRAM_TOKEN`, and the account ID shown there in `INSTAGRAM_USER_ID`.
4. Call the `refresh_token` tool once (or run `auth.ensure_token_fresh()`) to populate `INSTAGRAM_TOKEN_EXPIRES_AT`.

## Token lifecycle

- Tokens from this flow are long-lived (~60 days) but not permanent.
- `server.py` opportunistically calls `auth.ensure_token_fresh()` before every tool call and refreshes automatically once fewer than 10 days remain, persisting the new token back to `.env`.
- This only fires when the server is actually invoked. If the server sits unused for the whole ~60-day window, the token can still expire — in that case, repeat the "Getting the first token" steps above.
- `check_token` reports the current status; `refresh_token` forces a refresh attempt.

## Tools

| Tool | Description |
|---|---|
| `check_token` | Report current token validity / days remaining |
| `refresh_token` | Force a token refresh if within 10 days of expiry |
| `get_media` | List recent media posts |
| `get_media_detail` | Get details for one media post |
| `publish_photo` | Publish a photo to the feed |
| `publish_video` | Publish a video/Reel to the feed |
| `publish_story_photo` | Publish a photo as a Story |
| `get_comments` | List comments on a media post |
| `reply_to_comment` | Reply to a comment |
| `hide_comment` | Hide/unhide a comment |
| `delete_comment` | Delete a comment |
| `add_comment` | Add a comment to a media post |
| `get_account_insights` | Account-level insights (impressions, reach, etc.) |
| `get_media_insights` | Insights for a specific media post |
| `get_follower_demographics` | Follower breakdown by age/city/country/gender |
| `get_conversations` | List DM conversation threads |
| `get_messages` | List messages in a DM thread |
| `send_message` | Send a DM (only to users who have already messaged the account — Instagram does not allow cold outreach) |

## Testing

```
pip install -r requirements-dev.txt
pytest
```

The test suite mocks all Instagram API calls (via `respx`) and uses dummy credentials — it never touches your real `.env` or the live API. It covers:
- `auth.py` — expiry calculation, when a refresh is skipped vs. triggered, and that a failed refresh raises instead of failing silently.
- `graph.py` — request building (auth param, JSON body) and error handling.
- `tools/*.py` — each tool's request shape and response handling, including the photo/video/story publish-and-poll flow.
- `server.py` — tool dispatch, and that the pre-call token check doesn't block other tools if it fails.

## Notes

- Required permissions: `instagram_business_basic`, `instagram_business_manage_messages`, `instagram_business_content_publish`, `instagram_business_manage_insights`, `instagram_business_manage_comments`.
- `.env` holds a live access token — never commit it. `.gitignore` already excludes it.
