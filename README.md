# YouTube Audience Mood Analyzer (React + FastAPI + VADER)

Paste a YouTube video URL in the React UI. The FastAPI backend fetches the video + up to 200 comments via **YouTube Data API v3**, runs **VADER** sentiment analysis, and returns JSON for charts (sentiment distribution, mood score, keywords, and sample comments).

## 1. Prerequisites

- Python 3.10+
- Node.js 18+
- A YouTube Data API v3 key

## 2. Backend setup

1. Open `backend/` in a terminal.
2. Create and activate a virtual environment (example):
   - PowerShell:
     - `python -m venv .venv`
     - `.\\.venv\\Scripts\\Activate.ps1`
3. Install deps:
   - `pip install -r requirements.txt`
4. Configure env:
   - Copy `backend/.env.example` to `backend/.env` and set `YOUTUBE_API_KEY`.

Run the backend:

- `uvicorn backend.main:app --reload --port 8000`

## 3. Frontend setup

1. Open `frontend/` in a terminal.
2. Install deps:
   - `npm install`
3. Configure env:
   - Copy `frontend/.env.example` to `frontend/.env` if needed.

Run the frontend:

- `npm run dev`

## 4. Usage

1. Start the backend and frontend.
2. Visit the React app in your browser (Vite default: `http://localhost:5173`).
3. Paste a YouTube URL and click `Analyze`.

## API

- `GET /api/health` -> `{ "status": "ok" }`
- `POST /api/analyze`
  - Request JSON: `{ "videoUrl": "...", "maxComments": 200 }`
  - Response JSON includes:
    - `video` (title, channelTitle, thumbnailUrl, videoId)
    - `sentiments` (`positive|neutral|negative` each with `count` and `percent`)
    - `moodScore` (VADER compound average in `[-1, 1]`)
    - `keywords` (top words)
    - `sampleComments`

