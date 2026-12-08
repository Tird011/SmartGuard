# SmartGuard-Vision - Phase 1 (v1.2)

> Branch `localized-web-version`: the desktop app is being turned into a local web system.
> The finished desktop app is tagged `v1.0-desktop` (`git checkout v1.0-desktop`).

![SmartGuard-Vision](assets/logo_256.png)

Local-first campus checkpoint monitor: camera + YOLOv8 check uniform / ID lanyard, an ESP32 opens
the gate, flagged students go to a review queue, and every case ends up in a local SQLite audit log.

## Run (Windows)

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy your_weights.pt models\smartguard_yolov8.pt
python main.py
```

Without the weights the app still starts (detection off, manual entry and records work).
The first document scan downloads the EasyOCR English model, so do one scan while online.

## Flow

```
camera -> worker/inference.py (YOLOv8) -> worker/policy.py (today's dress code)
       -> worker/engine.py (stable verdict + cooldown)
            pass : worker/serial_link.py -> ESP32 opens gate (Tier 1)
            flag : snapshot + Pending record (database/db_manager.py) + red LED/buzzer
                   -> review queue card -> Confirm ->
                        Tier 2: scan ID/COR (worker/ocr.py), or
                        Tier 3: manual form (core/verification.py)
audit table (ui/audit_page.py) -> Save A Copy -> PDF / Excel (core/report.py)
```

| Folder | What is in it |
|---|---|
| `worker/` | gate-side code, frozen logic: `inference.py` (YOLO), `policy.py`, `engine.py`, `camera.py`, `ocr.py`, `serial_link.py` (ESP32), `events.py` (contract v1) |
| `core/` | config, verification, report export |
| `database/` | `db_manager.py`: `students` + `records` tables (names always split, date and time separate) |
| `backend/` | FastAPI backend (web version, in progress). `app/schemas/` = contract v1 |
| `frontend/` | React dashboard (web version, in progress). `src/types.ts` = contract v1 |
| `docs/adr/` | architecture decisions for the web version |
| `firmware/` | Arduino sketch for the ESP32 (edit the pin numbers at the top) |
| `ui/` | PyQt5 window, queue cards, dialogs, audit page |

## Settings you will want to change (`core/config.py`)

- `STUDENT_NUMBER_PATTERN`: the student number format (already set to the school IDs: 5-2-4 digits).
- `SERIAL_PORT` (or env `SG_SERIAL_PORT`), `CAMERA_INDEX`, `WASH_DAY_WEEKDAY`, `CONFIDENCE_THRESHOLD`.
- `SG_HARDWARE=0` runs without the ESP32.
- `SG_DATA_DIR` moves the database, snapshots, reports and settings to another folder.
- `SG_CAMERA_SOURCE` reads a network camera stream (RTSP/HTTP URL) instead of a USB camera.
- The camera can also be picked inside the app: **Camera Settings**.

## Model

Trained YOLOv8n with four classes: `uniform`, `civilian_wear`, `id_lanyard`, `person`. Put the weights at `models/smartguard_yolov8.pt`. The app checks the
class names when it loads the weights.

## Docker (Phase 1 container)

Needs Docker Desktop (Windows) or Docker Engine (Linux). Put the weights in `models/` first.

```
docker compose build                    # first time 10-20 min, image about 3 GB
docker compose run --rm tests           # whole test suite inside the container
```

Run the app (pick the line for your PC):

```
# Windows + Docker Desktop: window through WSLg
docker compose -f compose.yaml -f compose.windows.yaml up smartguard
# Linux: X11 window + USB webcam + ESP32 (run "xhost +local:docker" first)
docker compose -f compose.yaml -f compose.linux.yaml up smartguard
```

Database, snapshots, reports and the camera choice are saved in `./data` on the host.

What works where:

| | Native Windows (`python main.py`) | Docker Desktop on Windows | Docker on Linux |
|---|---|---|---|
| App window, queue, records, export | yes | yes (WSLg) | yes |
| USB webcam | yes | no: use a network stream, `SG_CAMERA_SOURCE` | yes (`/dev/video0`) |
| ESP32 gate (USB serial) | yes | no | yes (`/dev/ttyUSB0`) |
| ID/COR scan | yes | yes (with a camera stream) | yes |

Docker Desktop cannot hand USB devices to a container. For the live checkpoint on Windows,
run the app natively; use Docker there for the tests and as a reproducible build.

## Tests

```
pip install pytest
python -m pytest tests
```
