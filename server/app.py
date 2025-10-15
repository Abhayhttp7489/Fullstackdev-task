import os
import signal
import uuid
import subprocess
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from pymongo import MongoClient

from config import MONGODB_URI, DB_NAME, STREAMS_DIR, FFMPEG_PATH


def create_app():
    app = Flask(
        __name__,
        static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), "static"),
        static_url_path="/static",
    )
    CORS(app)

    # Ensure streams dir exists
    Path(STREAMS_DIR).mkdir(parents=True, exist_ok=True)

    # DB
    client = MongoClient(MONGODB_URI)
    db = client[DB_NAME]
    app.db = db

    # In-memory process registry {stream_id: Popen}
    app.stream_processes = {}
    # In-memory overlays fallback when MongoDB is unavailable
    app.overlays_mem = []

    # Register blueprints
    from routes.overlays import overlays_bp
    app.register_blueprint(overlays_bp, url_prefix="/api/overlays")

    @app.route("/")
    def index():
        return jsonify({
            "name": "Livestream Overlay API",
            "health": "/api/health",
            "stream_start": "POST /api/stream/start",
            "stream_stop": "POST /api/stream/stop/<streamId>",
            "overlays": "/api/overlays/",
            "docs": "/api/docs",
        })

    @app.route("/api/docs")
    def api_docs():
        docs_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "api.md")
        try:
            with open(docs_path, "r", encoding="utf-8") as f:
                content = f.read()
            return content, 200, {"Content-Type": "text/plain; charset=utf-8"}
        except Exception:
            return jsonify({"error": "API docs not found"}), 404

    @app.route("/api/stream/start", methods=["POST"])
    def start_stream():
        data = request.get_json(force=True)
        rtsp_url = data.get("rtspUrl")
        stream_id = data.get("streamId") or str(uuid.uuid4())
        if not rtsp_url:
            return jsonify({"error": "rtspUrl is required"}), 400

        out_dir = os.path.join(STREAMS_DIR, stream_id)
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        playlist_path = os.path.join(out_dir, "index.m3u8")

        # If an existing process exists, stop it first
        old_proc = app.stream_processes.get(stream_id)
        if old_proc and old_proc.poll() is None:
            try:
                old_proc.terminate()
            except Exception:
                pass

        ffmpeg_cmd = [
            FFMPEG_PATH,
            "-rtsp_transport",
            "tcp",
            "-i",
            rtsp_url,
            "-fflags",
            "nobuffer",
            "-flags",
            "-global_header",
            "-hls_time",
            "1",
            "-hls_list_size",
            "4",
            "-hls_flags",
            "delete_segments+append_list",
            "-f",
            "hls",
            playlist_path,
        ]

        try:
            proc = subprocess.Popen(
                ffmpeg_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=0,
            )
            app.stream_processes[stream_id] = proc
        except FileNotFoundError:
            return jsonify({
                "error": "FFmpeg not found. Install FFmpeg or set FFMPEG_PATH env var.",
            }), 500

        hls_url = f"/static/streams/{stream_id}/index.m3u8"
        return jsonify({"streamId": stream_id, "hlsUrl": hls_url})

    @app.route("/api/stream/stop/<stream_id>", methods=["POST"])
    def stop_stream(stream_id):
        proc = app.stream_processes.get(stream_id)
        if not proc:
            return jsonify({"status": "not_found"}), 404
        try:
            if proc.poll() is None:
                proc.terminate()
        except Exception:
            pass
        # Optionally clean up files
        return jsonify({"status": "stopped"})

    @app.route("/api/health")
    def health():
        return jsonify({"status": "ok"})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)