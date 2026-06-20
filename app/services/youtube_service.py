from urllib.parse import parse_qs, urlparse

from app.config import get_settings


def extract_video_id(url: str) -> str | None:
    parsed = urlparse(url)

    if parsed.hostname in {"youtu.be", "www.youtu.be"}:
        return parsed.path.lstrip("/") or None

    if parsed.hostname in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
        if parsed.path == "/watch":
            return parse_qs(parsed.query).get("v", [None])[0]
        if parsed.path.startswith("/shorts/") or parsed.path.startswith("/embed/"):
            return parsed.path.split("/")[2] or None

    return None


async def get_video_summary(video_id: str) -> str:
    settings = get_settings()
    if not settings.youtube_api_key:
        return (
            f"Video ID: {video_id}\n\n"
            "YouTube API is not configured yet. Add YOUTUBE_API_KEY to .env "
            "to fetch metadata for this video."
        )

    try:
        from googleapiclient.discovery import build

        youtube = build("youtube", "v3", developerKey=settings.youtube_api_key)
        response = (
            youtube.videos()
            .list(part="snippet,statistics", id=video_id)
            .execute()
        )
        items = response.get("items", [])
        if not items:
            return "No video metadata found."

        item = items[0]
        snippet = item["snippet"]
        stats = item.get("statistics", {})
        return (
            f"# {snippet.get('title', 'Untitled video')}\n\n"
            f"Channel: {snippet.get('channelTitle', 'Unknown')}\n"
            f"Views: {stats.get('viewCount', 'Unavailable')}\n\n"
            f"{snippet.get('description', '').strip()[:1200]}"
        )
    except Exception:
        return "Unable to fetch YouTube metadata right now."
