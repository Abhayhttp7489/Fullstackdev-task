Backend (Flask) for Livestream Player with Overlays

Setup
- Requires `Python 3.10+`, `pip`, `FFmpeg`, and access to a MongoDB instance.
- Set env vars or create `.env` in `server/`:
  - `MONGODB_URI` (default `mongodb://localhost:27017/`)
  - `DB_NAME` (default `livestream_overlay_app`)
  - `FFMPEG_PATH` (default `ffmpeg`)

Install
- Create a virtualenv and install deps:
  - `python -m venv .venv`
  - `.venv\\Scripts\\activate` (Windows)
  - `pip install -r server/requirements.txt`

Run
- `python server/app.py`
- Health check: `GET http://localhost:5000/api/health`

Streaming
- Start stream: `POST /api/stream/start` with JSON `{ "rtspUrl": "rtsp://..." }`
- Response includes `hlsUrl` like `/static/streams/<streamId>/index.m3u8` that the frontend can play via HLS.js.
- Stop stream: `POST /api/stream/stop/<streamId>`

Notes
- Browsers cannot play RTSP directly; FFmpeg transcodes RTSP to HLS (m3u8 + ts segments).
- Ensure FFmpeg is installed and accessible in `PATH`.