from __future__ import annotations

import json
from pathlib import Path

from .utils import PipelineError, read_json


def _approved(output_dir: Path) -> dict:
    approval_path=output_dir/"approval.json"
    qc_path=output_dir/"qa"/"qc_report.json"
    if not approval_path.exists():
        raise PipelineError("Publishing is blocked until approval.template.json is completed and saved as approval.json")
    if not qc_path.exists():
        raise PipelineError("Publishing is blocked because qc_report.json is missing")
    approval=read_json(approval_path); qc=read_json(qc_path)
    required=["approved","qc_passed","visuals_approved","audio_approved","factual_claims_verified","asset_rights_verified"]
    missing=[key for key in required if approval.get(key) is not True]
    if not qc.get("passed"):
        missing.append("machine QC did not pass")
    if missing:
        raise PipelineError("Publishing approval is incomplete: "+", ".join(missing))
    if not approval.get("reviewer") or not approval.get("reviewed_at"):
        raise PipelineError("Publishing approval must identify the reviewer and review time")
    return approval


def publish_youtube(
    output_dir: Path,
    *,
    title: str,
    description: str,
    privacy: str="private",
    client_secrets: Path=Path("client_secret.json"),
    token_path: Path=Path("youtube_token.json"),
) -> str:
    _approved(output_dir)
    if len(title)>100:
        raise PipelineError("YouTube title exceeds 100 characters")
    if privacy not in {"private","unlisted","public"}:
        raise PipelineError("privacy must be private, unlisted, or public")
    video=output_dir/"final.mp4"
    if not video.exists():
        raise PipelineError("final.mp4 is missing")
    try:
        from google.auth.transport.requests import Request  # type: ignore
        from google.oauth2.credentials import Credentials  # type: ignore
        from google_auth_oauthlib.flow import InstalledAppFlow  # type: ignore
        from googleapiclient.discovery import build  # type: ignore
        from googleapiclient.http import MediaFileUpload  # type: ignore
    except Exception as exc:
        raise PipelineError("Install requirements-publish.txt before YouTube publishing") from exc
    scopes=["https://www.googleapis.com/auth/youtube.upload"]
    credentials=None
    if token_path.exists():
        credentials=Credentials.from_authorized_user_file(str(token_path),scopes)
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
    if not credentials or not credentials.valid:
        if not client_secrets.exists():
            raise PipelineError(f"YouTube OAuth client file is missing: {client_secrets}")
        flow=InstalledAppFlow.from_client_secrets_file(str(client_secrets),scopes)
        credentials=flow.run_local_server(port=0)
        token_path.write_text(credentials.to_json(),encoding="utf-8")
    service=build("youtube","v3",credentials=credentials)
    request=service.videos().insert(
        part="snippet,status",
        body={"snippet":{"title":title,"description":description,"categoryId":"28"},"status":{"privacyStatus":privacy}},
        media_body=MediaFileUpload(str(video),chunksize=-1,resumable=True),
    )
    response=None
    while response is None:
        _,response=request.next_chunk()
    return str(response["id"])
