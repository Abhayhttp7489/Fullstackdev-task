Livestream App (Flask + React + MongoDB)

Overview
- Landing page plays a livestream converted from an RTSP URL (via FFmpeg to HLS) and lets you add draggable/resizable overlays (text or image).
- Backend provides CRUD API for overlay settings and manages FFmpeg processes for RTSP → HLS conversion.

Tech Stack
- `Python` (Flask)
- `MongoDB`
- `React` (Vite)
- `FFmpeg` for RTSP → HLS conversion, `hls.js` for playback in the browser.

Quick Start
1) Prereqs
   - Install `FFmpeg` and ensure `ffmpeg` is in your `PATH`.
   - Have a MongoDB instance running (local or Atlas).

2) Backend
   - Create virtualenv and install deps:
     - `python -m venv .venv`
     - `.venv\\Scripts\\activate`
     - `pip install -r server/requirements.txt`
   - Optional: create `server/.env` to set:
     - `MONGODB_URI=...`
     - `DB_NAME=livestream_overlay_app`
     - `FFMPEG_PATH=ffmpeg`
   - Run: `python server/app.py` (listens on `http://localhost:5000`)

3) Frontend
   - From `client/`: `npm run dev`
   - Open `http://localhost:5173`

Using the App
- Enter a valid RTSP URL (you can use a temporary source from services like `rtsp.me` or `rtsp.stream`).
- Click `Play` to start the FFmpeg transcode and begin HLS playback.
- Use the overlays editor:
  - Add `Text` overlays or `Image URL` overlays (logo from a reachable URL).
  - Drag/resize overlays directly on the video.
  - Adjust opacity and z-index; delete when needed.

API Docs
- See `server/docs/api.md` for the complete list of CRUD endpoints.

Notes
- Browsers do not support RTSP natively; conversion to HLS is required.
- Ensure FFmpeg is installed; the backend will error if it cannot spawn FFmpeg.
- For production or multi-user scenarios, consider persisting stream processes and hardening the process management.