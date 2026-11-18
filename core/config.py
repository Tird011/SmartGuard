"""Central configuration for SmartGuard-Vision.

Every value can be overridden with an environment variable (SG_*) so the same
code runs on the dev laptop and the checkpoint PC without edits.
"""
import os

# --- Base Paths ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
LOGO_PATH = os.path.join(ASSETS_DIR, "logo.png")
# Everything the app writes (database, snapshots, reports, settings.json) lives in DATA_DIR.
# Default: the project folder. Docker sets SG_DATA_DIR=/data so it survives container rebuilds.
DATA_DIR = os.getenv("SG_DATA_DIR", BASE_DIR)
DATABASE_PATH = os.getenv("SG_DATABASE_PATH", os.path.join(DATA_DIR, "smartguard.db"))
SNAPSHOTS_DIR = os.path.join(DATA_DIR, "snapshots")
REPORTS_DIR = os.path.join(DATA_DIR, "reports")
SETTINGS_PATH = os.getenv("SG_SETTINGS_PATH", os.path.join(DATA_DIR, "settings.json"))

for _d in (MODELS_DIR, SNAPSHOTS_DIR, REPORTS_DIR):
    os.makedirs(_d, exist_ok=True)

# --- AI & Computer Vision Settings ---
YOLO_MODEL_PATH = os.getenv("SG_MODEL_PATH", os.path.join(MODELS_DIR, "smartguard_yolov8.pt"))
YOLO_IMGSZ = 960              # was 640; the model was trained at 1280, and 640 loses the small lanyards
CONFIDENCE_THRESHOLD = 0.5    # was 0.85; this model's confidences sit around 0.3-0.8
MIN_DETECTION_CONFIDENCE = 0.35    # detections below this are ignored entirely
CLASS_NAMES = ["uniform", "civilian_wear", "id_lanyard", "person"]   # "person" added
INFERENCE_EVERY_N_FRAMES = 3       # run YOLO every Nth frame (keeps CPU-only laptops smooth)
STABLE_DETECTIONS = 2              # same verdict on N checks in a row before acting (kills flicker)
PASS_COOLDOWN_SEC = 6              # don't re-open the gate for the same person standing there
VIOLATION_COOLDOWN_SEC = 10        # don't queue duplicate cards for the same person

# --- Camera Settings ---
# Which camera: pick it in the app (Camera Settings) - saved in settings.json.
# SG_CAMERA_INDEX still overrides it.
def _saved_camera_index() -> int:
    import json
    try:
        with open(SETTINGS_PATH, encoding="utf-8") as f:
            return int(json.load(f).get("camera_index", 0))
    except (OSError, ValueError, TypeError, AttributeError):
        return 0


CAMERA_INDEX = int(os.getenv("SG_CAMERA_INDEX", "") or _saved_camera_index())
# Optional: read the camera from a network stream instead of a USB index, e.g.
# "rtsp://192.168.1.20:8554/cam" or "http://host.docker.internal:8080/video".
# Used inside Docker on Windows, where USB webcams cannot be passed into the container.
CAMERA_SOURCE = os.getenv("SG_CAMERA_SOURCE", "")
FRAME_WIDTH = 1920
FRAME_HEIGHT = 1080

# --- Hardware (ESP32) Settings ---
SERIAL_PORT = os.getenv("SG_SERIAL_PORT", "AUTO")   # "AUTO" finds the ESP32 by itself; or e.g. "COM5"
BAUD_RATE = 115200
SERIAL_TIMEOUT = 1                 # seconds
ENABLE_HARDWARE = os.getenv("SG_HARDWARE", "1") == "1"

# --- Policy Engine Settings ---
WASH_DAY_WEEKDAY = 2               # datetime.weekday(): Mon=0 ... Wed=2

# --- Identification (Tier 2 OCR / Tier 3 manual) ---
# Student number as printed on the school IDs: 5 digits - 2 digits - 4 digits (e.g. 04141-24-0549).
# Separators may be read by OCR as a space, dot, underscore or long dash, so those are accepted too.
STUDENT_NUMBER_PATTERN = r"\b\d{5}[-–—_. ]\d{2}[-–—_. ]\d{4}\b"
# --- Pending (unidentified) queue records ---
# A flagged record nobody verified is deleted (with its snapshot) once it is this old.
PENDING_EXPIRY_HOURS = 5
PENDING_SWEEP_MINUTES = 10      # how often the app checks for expired pending records
OCR_GPU = False
# One frame read at least this confidently counts as two agreeing frames (see ScanVoter).
OCR_ACCEPT_CONFIDENCE = 0.6
SCAN_INTERVAL_MS = 1500            # how often the scan dialog tries to read the document
OPEN_GATE_ON_VERIFY = True         # a guard-cleared / document-verified student opens the gate
