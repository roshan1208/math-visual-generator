"""Read-only YouTube channel report: every video's views, watch time, retention and traffic sources.

    python Math_visual_generator/channel/yt_report.py            # since 2026-12-01
    python Math_visual_generator/channel/yt_report.py --since 2026-12-20

Scopes are read-only (youtube.readonly, yt-analytics.readonly): this script can't upload, edit or delete anything.
The OAuth client file comes from YT_ANALYTICS_CLIENT_FILE (.env), else secrets/client_secret_yt_analytics.json.
The sign-in token is cached beside this file (.yt_analytics_token.json, gitignored by *token*.json).
Impressions and impressions CTR are not offered by the API: read those in Studio.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SCOPES = ["https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]
TOKEN = HERE / ".yt_analytics_token.json"
SHORT_MAX_S = 90  # our reels are 15-30 s and our shortest long video is 1:47


def credentials() -> Credentials:
    load_dotenv(ROOT / ".env")
    client = Path(os.environ.get("YT_ANALYTICS_CLIENT_FILE") or ROOT / "secrets" / "client_secret_yt_analytics.json")
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
    if creds and creds.valid:
        return creds
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        if not client.exists():
            raise SystemExit(f"OAuth client file not found: {client}")
        creds = InstalledAppFlow.from_client_secrets_file(str(client), SCOPES).run_local_server(
            port=0, prompt="select_account consent")
    TOKEN.write_text(creds.to_json(), encoding="utf-8")
    return creds


def seconds(iso: str) -> int:
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return ((d * 24 + h) * 60 + mi) * 60 + s


def safe(fn, default=None):
    try:
        return fn()
    except HttpError as e:
        print(f"  ! API error: {e.status_code} {e.reason}")
        return default


def channel_videos(yt):
    ch = yt.channels().list(part="snippet,statistics,contentDetails", mine=True).execute()["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, token = [], None
    while True:
        page = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50,
                                       pageToken=token).execute()
        ids += [i["contentDetails"]["videoId"] for i in page["items"]
                if i["contentDetails"]["videoId"] not in ids]
        token = page.get("nextPageToken")
        if not token:
            break
    videos = []
    for k in range(0, len(ids), 50):
        for v in yt.videos().list(part="snippet,contentDetails,statistics,status",
                                  id=",".join(ids[k:k + 50])).execute()["items"]:
            dur = seconds(v["contentDetails"]["duration"])
            videos.append({
                "id": v["id"], "title": v["snippet"]["title"],
                "published": v["snippet"]["publishedAt"][:10],
                "privacy": v["status"]["privacyStatus"], "duration_s": dur,
                "kind": "short" if dur <= SHORT_MAX_S else "long",
                "views": int(v["statistics"].get("viewCount", 0)),
                "likes": int(v["statistics"].get("likeCount", 0)),
                "comments": int(v["statistics"].get("commentCount", 0)),
            })
    return ch, videos


def analytics(yta, since: str, until: str, videos: list[dict]) -> dict:
    q = lambda **kw: yta.reports().query(ids="channel==MINE", startDate=since, endDate=until, **kw).execute()
    out = {"daily": [], "per_video": {}, "traffic": {}, "stayed_30s": {}}
    r = safe(lambda: q(dimensions="day", metrics="views,estimatedMinutesWatched,subscribersGained,subscribersLost",
                       sort="day"))
    if r:
        out["daily"] = r.get("rows", [])
    r = safe(lambda: q(dimensions="video", sort="-views", maxResults=200,
                       metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,"
                               "subscribersGained,likes,shares"))
    if r:
        cols = [c["name"] for c in r["columnHeaders"]]
        for row in r.get("rows", []):
            out["per_video"][row[0]] = dict(zip(cols[1:], row[1:]))
    public = [v for v in videos if v["privacy"] == "public"]
    for v in public:
        r = safe(lambda: q(dimensions="insightTrafficSourceType", metrics="views", filters=f"video=={v['id']}",
                           sort="-views"))
        if r and r.get("rows"):
            out["traffic"][v["id"]] = {s: n for s, n in r["rows"]}
        if v["kind"] == "long" and v["duration_s"] > 30:
            r = safe(lambda: q(dimensions="elapsedVideoTimeRatio", metrics="audienceWatchRatio",
                               filters=f"video=={v['id']}"))
            if r and r.get("rows"):
                target = 30 / v["duration_s"]
                ratio, watch = min(r["rows"], key=lambda row: abs(row[0] - target))
                out["stayed_30s"][v["id"]] = round(watch * 100)
    return out


# API names → Studio's names (SUBSCRIBER is Studio's "Browse features": home feed + subscriptions)
SOURCE_NAMES = {"SUBSCRIBER": "browse", "RELATED_VIDEO": "suggested", "SHORTS": "shorts feed", "YT_SEARCH": "search",
                "NO_LINK_OTHER": "direct", "SHORTS_CONTENT_LINKS": "shorts link", "YT_CHANNEL": "channel page",
                "NOTIFICATION": "notification", "YT_OTHER_PAGE": "other YT page", "EXT_URL": "external"}


def top_sources(traffic: dict) -> str:
    total = sum(traffic.values()) or 1
    return ", ".join(f"{SOURCE_NAMES.get(s, s.lower().replace('_', ' '))} {100 * n // total}%"
                     for s, n in sorted(traffic.items(), key=lambda kv: -kv[1])[:3])


def report(ch, videos, an, since, until) -> str:
    st = ch["statistics"]
    lines = [f"# YouTube report {until} (analytics {since} → {until}; lifetime views from the Data API)", "",
             f"Channel: {st.get('subscriberCount')} subscribers, {st.get('viewCount')} views, "
             f"{st.get('videoCount')} videos.", ""]
    if an["daily"]:
        last7 = an["daily"][-7:]
        lines += ["## Last 7 days", "| Day | Views | Minutes | Subs + | Subs − |", "|---|---|---|---|---|"]
        lines += [f"| {d} | {v} | {m} | {sg} | {sl} |" for d, v, m, sg, sl in last7] + [""]
    for kind, head in (("long", "Long videos"), ("short", "Shorts")):
        rows = sorted((v for v in videos if v["kind"] == kind and v["privacy"] == "public"),
                      key=lambda v: v["published"], reverse=True)
        if not rows:
            continue
        lines += [f"## {head}",
                  "| Published | Title | Len | Views | Avg viewed | Stayed 30 s | Subs + | Shares | Top traffic |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for v in rows:
            a = an["per_video"].get(v["id"], {})
            pct = a.get("averageViewPercentage")
            stayed = an["stayed_30s"].get(v["id"])
            lines.append(
                f"| {v['published']} | {v['title'][:60]} | {v['duration_s'] // 60}:{v['duration_s'] % 60:02d} | "
                f"{v['views']:,} | {f'{pct:.0f}%' if pct is not None else '–'} | "
                f"{f'{stayed}%' if stayed is not None else '–'} | {a.get('subscribersGained', '–')} | "
                f"{a.get('shares', '–')} | {top_sources(an['traffic'].get(v['id'], {})) or '–'} |")
        lines.append("")
    sched = [v for v in videos if v["privacy"] != "public"]
    if sched:
        lines += [f"Not public yet: {len(sched)} ({', '.join(v['title'][:30] for v in sched[:5])}…)", ""]
    lines.append("Analytics lag 1–3 days behind the Data API view counts; impressions/CTR are Studio-only.")
    return "\n".join(lines) + "\n"


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="2026-12-01")
    args = ap.parse_args()
    until = dt.date.today().isoformat()
    creds = credentials()
    yt = build("youtube", "v3", credentials=creds)
    yta = build("youtubeAnalytics", "v2", credentials=creds)
    ch, videos = channel_videos(yt)
    title = ch["snippet"]["title"]
    print(f"Signed in to channel: {title}")
    if "number" not in title.lower():
        TOKEN.unlink(missing_ok=True)
        raise SystemExit(f"Wrong channel ({title}). Run again and pick the NUMBERSTRUCK channel at sign-in.")
    print(f"{len(videos)} videos found; pulling analytics…")
    an = analytics(yta, args.since, until, videos)
    out = HERE / "yt_reports"
    out.mkdir(exist_ok=True)
    md = report(ch, videos, an, args.since, until)
    (out / f"{until}.md").write_text(md, encoding="utf-8")
    (out / f"{until}.json").write_text(json.dumps({"videos": videos, "analytics": an}, indent=1), encoding="utf-8")
    print(md)
    print(f"Saved {out / (until + '.md')}")


if __name__ == "__main__":
    main()
