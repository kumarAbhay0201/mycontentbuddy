# YouTube Toolkit

A FastAPI web app for YouTube creator workflows: script generation, YouTube URL parsing, video metadata lookup, and video downloading.

## Project Structure

```text
app/
  main.py
  routes/
  services/
  templates/
  static/
  config.py
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

This scaffold already includes a `.env` file with empty API key placeholders. For production, set these values in your hosting environment instead of committing secrets.

## Environment Variables

| Name | Purpose |
| --- | --- |
| `SECRET_KEY` | Session signing key |
| `GEMINI_API_KEY` | Optional Gemini API key for script generation |
| `YOUTUBE_API_KEY` | Optional YouTube Data API key for metadata lookup |
| `MONTHLY_FREE_SCRIPT_LIMIT` | Free script generations allowed per month for the free plan |
| `SUBSCRIPTION_TABLE` | Supabase table that stores each user's plan |
| `SUBSCRIPTION_USER_ID_COLUMN` | User ID column in the subscription table |
| `SUBSCRIPTION_PLAN_COLUMN` | Plan column in the subscription table |
| `USAGE_LOGS_TABLE` | Supabase table that stores script generation logs |
| `USAGE_LOGS_USER_ID_COLUMN` | User ID column in the usage log table |

## Routes

| Route | Method | Purpose |
| --- | --- | --- |
| `/` | GET | Main toolkit screen |
| `/pricing` | GET | Pricing page |
| `/auth/login` | GET/POST | Demo email login |
| `/auth/logout` | POST | Clear session |
| `/scripts/generate` | POST | Generate a YouTube script |
| `/tools/video-summary` | POST | Parse a YouTube URL and return metadata |
| `/tools/download` | POST | Download a YouTube video file with yt-dlp |

## Downloading Videos

The download tool uses `yt-dlp[default]`. Use it only for videos you own, videos you have permission to download, or uses allowed by the video's license and applicable law.

Downloaded files are written to `app/static/downloads/` and ignored by Git.

For best quality downloads and format merging, install the `ffmpeg` binary on the host machine. The current app requests single-file MP4 downloads first so basic downloads can work without post-processing.

## Deploying on Railway

Railway can use `railway.json` directly. Add `SECRET_KEY`, `GEMINI_API_KEY`, and `YOUTUBE_API_KEY` as Railway environment variables.
