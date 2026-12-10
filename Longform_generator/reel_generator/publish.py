"""YouTube upload (live) / upload preview (dry-run), plus the social caption
text file used for manual posting to Instagram Reels (no Instagram API)."""
from __future__ import annotations

import os
from pathlib import Path

from reel_generator.script_gen import Script

YOUTUBE_UPLOAD_SCOPE = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN_CACHE = Path(".youtube_token.json")


def write_social_caption(script: Script, run_id: str, config: dict) -> Path:
    path = Path(config["pipeline"]["output_dir"]) / run_id / "social_caption.txt"
    hashtags = " ".join(script.hashtags)
    path.write_text(
        "=== YouTube Shorts ===\n"
        f"Title: {script.youtube_title}\n\n"
        f"Description:\n{script.youtube_description}\n\n"
        f"{hashtags}\n\n"
        "=== Instagram Reels (copy-paste) ===\n"
        f"{script.youtube_description}\n\n"
        f"{hashtags}\n",
        encoding="utf-8",
    )
    return path


def publish_video(video_path: Path, script: Script, config: dict) -> str | None:
    if config["pipeline"]["mode"] == "dry-run":
        print("[dry-run] would upload to YouTube:")
        print(f"  video:       {video_path}")
        print(f"  title:       {script.youtube_title}")
        print(f"  description: {script.youtube_description}")
        print(f"  tags:        {', '.join(script.hashtags)}")
        return None

    youtube = _get_youtube_client()
    return _call_youtube_upload(youtube, video_path, script)


def _get_youtube_client():
    secret_file = os.environ.get("YOUTUBE_CLIENT_SECRET_FILE")
    if not secret_file or not Path(secret_file).exists():
        raise RuntimeError(
            "publishing requires YOUTUBE_CLIENT_SECRET_FILE pointing to an OAuth "
            "client secret JSON (see .env.example)"
        )

    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    creds = None
    if TOKEN_CACHE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_CACHE), YOUTUBE_UPLOAD_SCOPE)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(secret_file, YOUTUBE_UPLOAD_SCOPE)
            creds = flow.run_local_server(port=0)
        TOKEN_CACHE.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def _call_youtube_upload(youtube, video_path: Path, script: Script) -> str:
    """The only network call in this module (live mode only)."""
    from googleapiclient.http import MediaFileUpload

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": script.youtube_title,
                "description": script.youtube_description,
                "tags": [tag.lstrip("#") for tag in script.hashtags],
                "categoryId": "28",  # Science & Technology
            },
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False},
        },
        media_body=MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True),
    )
    response = request.execute()
    _set_thumbnail(youtube, response["id"], Path(video_path).with_name("thumbnail.png"))
    return f"https://www.youtube.com/shorts/{response['id']}"


def _set_thumbnail(youtube, video_id: str, thumb_path: Path) -> None:
    """Best-effort: custom thumbnails need a phone-verified channel, so a
    refusal must never turn a successful upload into a failure."""
    if not thumb_path.exists():
        return
    try:
        from googleapiclient.http import MediaFileUpload

        youtube.thumbnails().set(
            videoId=video_id, media_body=MediaFileUpload(str(thumb_path), mimetype="image/png")
        ).execute()
    except Exception as exc:
        print(f"  thumbnail upload skipped: {exc}")
