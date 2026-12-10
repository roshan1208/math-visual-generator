"""Approval-gated YouTube publishing and social-caption export."""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from reel_generator.provenance import load_manifest
from reel_generator.qc import load_qc_report
from reel_generator.script_gen import Script

YOUTUBE_UPLOAD_SCOPE = ["https://www.googleapis.com/auth/youtube.upload"]


def write_social_caption(script: Script, run_id: str, config: dict) -> Path:
    run_dir = Path(config["pipeline"]["output_dir"]) / run_id
    path = run_dir / "social_caption.txt"
    hashtags = " ".join(script.hashtags)
    attributions = _attribution_text(run_dir)
    attribution_section = f"\n\nAsset credits:\n{attributions}" if attributions else ""
    path.write_text(
        "=== YouTube Shorts ===\n"
        f"Title: {script.youtube_title}\n\n"
        f"Description:\n{script.youtube_description}{attribution_section}\n\n"
        f"{hashtags}\n\n"
        "=== Instagram Reels (copy-paste) ===\n"
        f"{script.youtube_description}{attribution_section}\n\n"
        f"{hashtags}\n",
        encoding="utf-8",
    )
    return path


def publish_video(
    video_path: Path,
    script: Script,
    config: dict,
    *,
    privacy_status: str | None = None,
) -> str | None:
    """Upload after validating metadata, QC, rights and release approval."""
    requested_privacy = str(
        privacy_status or config.get("publish", {}).get("privacy_status", "private")
    ).lower()
    if requested_privacy not in {"private", "unlisted", "public"}:
        raise ValueError("privacy status must be private, unlisted, or public")
    _validate_metadata(script)
    run_dir = Path(video_path).parent
    _enforce_release_gates(run_dir, config, requested_privacy)

    description = _upload_description(script, run_dir)
    if config["pipeline"]["mode"] == "dry-run":
        print("[dry-run] validated YouTube upload preview:")
        print(f"  video:       {video_path}")
        print(f"  privacy:     {requested_privacy}")
        print(f"  title:       {script.youtube_title}")
        print(f"  description: {description[:240]}{'...' if len(description) > 240 else ''}")
        print(f"  tags:        {', '.join(script.hashtags)}")
        return None

    youtube = _get_youtube_client()
    return _call_youtube_upload(
        youtube,
        video_path,
        script,
        description=description,
        privacy_status=requested_privacy,
        category_id=str(config.get("publish", {}).get("category_id", "28")),
    )


def validate_approval(run_dir: str | Path, requested_privacy: str) -> dict[str, Any]:
    """Validate the human-created ``approval.json`` release record."""
    path = Path(run_dir) / "approval.json"
    if not path.is_file():
        raise RuntimeError(
            f"{requested_privacy} publishing requires {path.name}. Review "
            "approval_template.json, complete it, and save it as approval.json."
        )
    try:
        approval = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"invalid approval.json: {exc}") from exc
    if not isinstance(approval, dict):
        raise RuntimeError("approval.json must contain one JSON object")

    required_true = (
        "approved",
        "facts_verified",
        "rights_verified",
        "visual_qc_passed",
        "audio_qc_passed",
    )
    failures = [key for key in required_true if approval.get(key) is not True]
    if failures:
        raise RuntimeError("approval.json has incomplete release gates: " + ", ".join(failures))
    if not str(approval.get("reviewer", "")).strip():
        raise RuntimeError("approval.json requires a reviewer name")
    reviewed_at = str(approval.get("reviewed_at_utc", "")).strip()
    try:
        parsed = datetime.fromisoformat(reviewed_at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise RuntimeError("approval.json reviewed_at_utc must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise RuntimeError("approval.json reviewed_at_utc must include a timezone")
    release_privacy = str(approval.get("release_privacy", "")).lower()
    if release_privacy != requested_privacy:
        raise RuntimeError(
            f"approval.json authorizes {release_privacy or 'no privacy level'}, not {requested_privacy}"
        )
    return approval


def _enforce_release_gates(run_dir: Path, config: dict, requested_privacy: str) -> None:
    publish_config = config.get("publish", {})
    if bool(publish_config.get("require_qc_pass", True)):
        qc = load_qc_report(run_dir)
        if qc.get("status") != "pass":
            raise RuntimeError("publishing is blocked because qc_report.json does not pass")
    if (
        requested_privacy != "private"
        and bool(publish_config.get("require_approval_for_non_private", True))
    ):
        validate_approval(run_dir, requested_privacy)


def _validate_metadata(script: Script) -> None:
    errors: list[str] = []
    if len(script.youtube_title) > 100:
        errors.append(f"YouTube title has {len(script.youtube_title)} characters; maximum is 100")
    if not script.youtube_title.strip():
        errors.append("YouTube title is empty")
    if len(script.youtube_description) > 5000:
        errors.append("YouTube description exceeds 5000 characters")
    tags = [tag.lstrip("#") for tag in script.hashtags]
    if len(",".join(tags)) > 500:
        errors.append("combined YouTube tags exceed 500 characters")
    if errors:
        raise ValueError("invalid publish metadata:\n- " + "\n- ".join(errors))


def _get_youtube_client():
    secret_file = os.environ.get("YOUTUBE_CLIENT_SECRET_FILE")
    if not secret_file or not Path(secret_file).is_file():
        raise RuntimeError(
            "publishing requires YOUTUBE_CLIENT_SECRET_FILE pointing to an OAuth "
            "client-secret JSON file"
        )

    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    token_cache = _token_cache_path()
    credentials = None
    if token_cache.is_file():
        credentials = Credentials.from_authorized_user_file(str(token_cache), YOUTUBE_UPLOAD_SCOPE)
    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(secret_file, YOUTUBE_UPLOAD_SCOPE)
            credentials = flow.run_local_server(port=0)
        token_cache.parent.mkdir(parents=True, exist_ok=True)
        token_cache.write_text(credentials.to_json(), encoding="utf-8")
        try:
            token_cache.chmod(0o600)
        except OSError:
            pass
    return build("youtube", "v3", credentials=credentials, cache_discovery=False)


def _token_cache_path() -> Path:
    override = os.environ.get("YOUTUBE_TOKEN_FILE")
    if override:
        return Path(override).expanduser()
    base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "reel-generator" / "youtube-token.json"


def _call_youtube_upload(
    youtube,
    video_path: Path,
    script: Script,
    *,
    description: str,
    privacy_status: str,
    category_id: str,
) -> str:
    """The only YouTube network call in this module."""
    from googleapiclient.http import MediaFileUpload

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": script.youtube_title,
                "description": description,
                "tags": [tag.lstrip("#") for tag in script.hashtags],
                "categoryId": category_id,
            },
            "status": {
                "privacyStatus": privacy_status,
                "selfDeclaredMadeForKids": False,
            },
        },
        media_body=MediaFileUpload(
            str(video_path), mimetype="video/mp4", resumable=True, chunksize=8 * 1024 * 1024
        ),
    )
    response = request.execute()
    video_id = response.get("id")
    if not video_id:
        raise RuntimeError("YouTube upload completed without returning a video id")
    return f"https://www.youtube.com/shorts/{video_id}"


def _upload_description(script: Script, run_dir: Path) -> str:
    hashtags = " ".join(script.hashtags)
    attribution = _attribution_text(run_dir)
    sections = [script.youtube_description.strip(), hashtags]
    if attribution:
        sections.append("Asset credits:\n" + attribution)
    description = "\n\n".join(section for section in sections if section)
    if len(description) > 5000:
        raise ValueError("description plus required asset credits exceeds YouTube's 5000-character limit")
    return description


def _attribution_text(run_dir: Path) -> str:
    rows: list[str] = []
    for asset in load_manifest(run_dir).get("assets", []):
        if not (asset.get("source_url") or asset.get("creator")):
            continue
        creator = asset.get("creator") or "Unknown creator"
        provider = asset.get("provider") or "asset provider"
        source = asset.get("source_url")
        license_name = asset.get("license_name")
        pieces = [f"{creator} via {provider}"]
        if license_name:
            pieces.append(str(license_name))
        if source:
            pieces.append(str(source))
        rows.append(" — ".join(pieces))
    return "\n".join(dict.fromkeys(rows))
