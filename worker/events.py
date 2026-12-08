"""Frozen contract between the gate worker, the backend and the dashboard (v1).

The same shapes exist three times and must stay identical:
    worker/events.py                 (this file, plain dataclasses: the worker needs no web libraries)
    backend/app/schemas/             (Pydantic, validates everything the backend receives)
    frontend/src/types.ts            (TypeScript, what the dashboard renders)
tests/test_contract.py fails when they drift apart.

Values are the desktop app's own: violation labels come from worker/policy.py, record status and
verification method from database/db_manager.py. Nothing here changes what the gate does; the
worker fires the ESP32 from its local decision first, and only then reports the event.
"""
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

CONTRACT_VERSION = 1

# -- enums (string values, so they travel as plain JSON) -------------------------------------
RESULT_VIOLATION = "violation"          # policy.STATUS_VIOLATION
RESULT_UNCERTAIN = "uncertain"          # policy.STATUS_LOW_CONFIDENCE
RESULTS = (RESULT_VIOLATION, RESULT_UNCERTAIN)
# Compliant passes are not reported: the desktop app does not record them either (ADR 0002).

STATUSES = ("Pending", "Auto-Verified", "Manual Override")     # db_manager.STATUS_*
METHODS = ("AI", "ID/COR Scan", "Manual")                       # db_manager.METHOD_*
DECISIONS = ("verified", "dismissed")                           # dismissed = record deleted (ADR 0003)
REVIEW_METHODS = ("ID/COR Scan", "Manual")                      # how a guard identified the student

COMMANDS = ("open_gate", "start_scan", "stop_scan", "switch_camera", "list_cameras")
WORKER_MESSAGES = ("status", "scan_update", "cameras", "command_result")
FEED_MESSAGES = ("alert.new", "alert.updated", "alert.deleted", "scan.update", "worker.status")

THUMB_MAX_SIDE = 480                    # px, long side of frame_thumb_b64 (JPEG)


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


# -- worker -> backend: POST /events ----------------------------------------------------------
@dataclass
class AlertEvent:
    """One flagged checkpoint event, sent by the worker after the buzzer/LED already fired."""
    result: str                                  # one of RESULTS
    violation_type: str                          # policy label, e.g. "No Lanyard"
    confidence: float                            # 0..1, weakest detection that drove the verdict
    hardware_alert_fired: bool                   # the ESP32 accepted the WARN command
    frame_thumb_b64: Optional[str] = None        # JPEG of the flagged person, base64, no data: prefix
    source: str = "gate-1"
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=_now_iso)      # ISO 8601 with UTC offset

    def __post_init__(self):
        if self.result not in RESULTS:
            raise ValueError(f"result must be one of {RESULTS}, got {self.result!r}")
        if not 0.0 <= float(self.confidence) <= 1.0:
            raise ValueError(f"confidence must be 0..1, got {self.confidence!r}")
        if not self.violation_type or len(self.violation_type) > 120:
            raise ValueError("violation_type must be 1-120 characters")
        uuid.UUID(self.id)
        datetime.fromisoformat(self.timestamp)
        self.confidence = round(float(self.confidence), 4)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# -- backend -> worker: commands over WS /worker ----------------------------------------------
@dataclass
class WorkerCommand:
    type: str                                    # one of COMMANDS
    alert_id: Optional[str] = None               # start_scan: the record being identified
    camera_index: Optional[int] = None           # switch_camera
    command_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def __post_init__(self):
        if self.type not in COMMANDS:
            raise ValueError(f"unknown command {self.type!r}")

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WorkerCommand":
        return cls(**{k: data.get(k) for k in ("type", "alert_id", "camera_index", "command_id") if k in data})


# -- worker -> backend: messages over WS /worker ----------------------------------------------
@dataclass
class WorkerStatus:
    """Heartbeat, every few seconds. The dashboard's health badge is built from it."""
    hardware_state: str                          # serial_link: disabled | disconnected | connected
    camera_index: int
    camera_ok: bool
    scanning: bool
    firmware: str = ""                           # the ESP32 READY line, if connected
    source: str = "gate-1"
    timestamp: str = field(default_factory=_now_iso)
    type: str = "status"


@dataclass
class ScanUpdate:
    """Progress of an ID/COR scan (Tier 2). confirmed=True once two frames agree (ScanVoter)."""
    alert_id: str
    student_number: str = ""
    first_name: str = ""
    last_name: str = ""
    review: bool = False                         # name split uncertain: guard must check it
    confirmed: bool = False
    type: str = "scan_update"


@dataclass
class CameraInfoMsg:
    index: int
    name: str = ""
    width: int = 0
    height: int = 0
    in_use: bool = False


@dataclass
class Cameras:
    items: List[CameraInfoMsg] = field(default_factory=list)
    type: str = "cameras"


@dataclass
class CommandResult:
    command_id: str
    ok: bool
    message: str = ""
    type: str = "command_result"
