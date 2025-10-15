import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "livestream_overlay_app")

# Directory to place generated HLS streams
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STREAMS_DIR = os.path.join(BASE_DIR, "static", "streams")

FFMPEG_PATH = os.getenv("FFMPEG_PATH", "ffmpeg")