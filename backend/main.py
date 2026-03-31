import os
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    # When running as a package (recommended): `uvicorn backend.main:app`
    from .sentiment import analyze_sentiments
    from .youtube_api import extract_video_id, fetch_video_and_comments
except ImportError:  # pragma: no cover
    # When running from inside `backend/`: `uvicorn main:app`
    from sentiment import analyze_sentiments
    from youtube_api import extract_video_id, fetch_video_and_comments


load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

app = FastAPI(title="YouTube Audience Mood Analyzer")

cors_origins_env = os.getenv("CORS_ORIGINS", "*")
cors_origins = [o.strip() for o in cors_origins_env.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    videoUrl: str
    maxComments: Optional[int] = 200


@app.get("/api/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/api/analyze")
def analyze(req: AnalyzeRequest) -> Dict[str, Any]:
    try:
        video_id = extract_video_id(req.videoUrl)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    max_comments = req.maxComments or 200
    max_comments = max(1, min(int(max_comments), 200))

    try:
        video_item, comments = fetch_video_and_comments(video_id, max_comments=max_comments)
        sentiment_data = analyze_sentiments(comments)
    except RuntimeError as e:
        # e.g. missing API key
        raise HTTPException(status_code=500, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Upstream/API error: {e}")

    snippet = video_item.get("snippet", {}) or {}
    title = snippet.get("title", "")
    channel_title = snippet.get("channelTitle", "")
    thumbnails = snippet.get("thumbnails", {}) or {}
    thumbnail_url = (
        (thumbnails.get("high") or {}).get("url")
        or (thumbnails.get("medium") or {}).get("url")
        or (thumbnails.get("default") or {}).get("url")
        or ""
    )

    return {
        "video": {"videoId": video_id, "title": title, "channelTitle": channel_title, "thumbnailUrl": thumbnail_url},
        **sentiment_data,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")), reload=True)

