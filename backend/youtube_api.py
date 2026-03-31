import os
import re
from typing import Any, Dict, List, Optional, Tuple

import requests


_VIDEO_ID_RE = re.compile(
    r"^(?P<id>[a-zA-Z0-9_-]{11})$"
)

_YOUTUBE_ID_PATTERNS = [
    re.compile(r"youtu\.be/(?P<id>[a-zA-Z0-9_-]{11})"),
    re.compile(r"youtube\.com/watch\?v=(?P<id>[a-zA-Z0-9_-]{11})"),
    re.compile(r"youtube\.com/shorts/(?P<id>[a-zA-Z0-9_-]{11})"),
    re.compile(r"youtube\.com/embed/(?P<id>[a-zA-Z0-9_-]{11})"),
]


def extract_video_id(video_url_or_id: str) -> str:
    if not video_url_or_id:
        raise ValueError("Missing video URL.")

    s = video_url_or_id.strip()
    m = _VIDEO_ID_RE.match(s)
    if m:
        return m.group("id")

    for pat in _YOUTUBE_ID_PATTERNS:
        m = pat.search(s)
        if m:
            return m.group("id")

    raise ValueError("Could not extract YouTube video id from provided input.")


def _youtube_api_key() -> str:
    key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Missing YOUTUBE_API_KEY env var.")
    return key


def _youtube_request(params: Dict[str, Any]) -> Dict[str, Any]:
    api_key = _youtube_api_key()
    endpoint = params.pop("_endpoint")
    url = f"https://www.googleapis.com/youtube/v3/{endpoint}"
    params = {**params, "key": api_key}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return r.json()


def fetch_video_metadata(video_id: str) -> Dict[str, Any]:
    res = _youtube_request(
        {
            "_endpoint": "videos",
            "part": "snippet",
            "id": video_id,
        }
    )
    items = res.get("items", []) or []
    if not items:
        raise ValueError("No video metadata found.")
    return items[0]


def fetch_comments(video_id: str, *, max_comments: int = 200, page_size: int = 100) -> List[str]:
    """
    Fetches up to `max_comments` top-level comments using `commentThreads`.
    """
    if max_comments <= 0:
        return []

    comments: List[str] = []
    next_page_token: Optional[str] = None

    while len(comments) < max_comments:
        remaining = max_comments - len(comments)
        size = min(page_size, remaining)

        params: Dict[str, Any] = {
            "_endpoint": "commentThreads",
            "part": "snippet",
            "videoId": video_id,
            "textFormat": "plainText",
            "maxResults": size,
            "order": "relevance",
        }
        if next_page_token:
            params["pageToken"] = next_page_token

        res = _youtube_request(params)
        items = res.get("items", []) or []

        for it in items:
            top = it.get("snippet", {}).get("topLevelComment", {}) or {}
            text = top.get("snippet", {}).get("textDisplay") or top.get("snippet", {}).get("textOriginal") or ""
            if text:
                comments.append(text)
                if len(comments) >= max_comments:
                    break

        next_page_token = res.get("nextPageToken")
        if not next_page_token:
            break

    return comments[:max_comments]


def fetch_video_and_comments(video_id: str, *, max_comments: int = 200) -> Tuple[Dict[str, Any], List[str]]:
    video_item = fetch_video_metadata(video_id)
    comments = fetch_comments(video_id, max_comments=max_comments)
    return video_item, comments

