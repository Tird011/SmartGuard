"""REST shapes (contract v1). Mirrors worker/events.py and frontend/src/types.ts."""
import re
from datetime import datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Result = Literal["violation", "uncertain"]
Status = Literal["Pending", "Auto-Verified", "Manual Override"]
Method = Literal["AI", "ID/COR Scan", "Manual"]
Decision = Literal["verified", "dismissed"]
ReviewMethod = Literal["ID/COR Scan", "Manual"]

# Same rules as the desktop manual form (core/verification.validate).
_NUMBER_OK = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-]*$")


def _name(value: str, label: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError(f"{label} is required.")
    if len(value) > 60 or any(ch.isdigit() for ch in value):
        raise ValueError(f"{label} must be text only (max 60 characters).")
    return value


def _number(value: str) -> str:
    value = value.strip().upper()
    if not value:
        raise ValueError("Student number is required.")
    if len(value) > 20 or not _NUMBER_OK.match(value):
        raise ValueError("Student number may only contain letters, digits and hyphens.")
    return value


class AlertEvent(BaseModel):
    """POST /events: one flagged event from the worker (the buzzer/LED already fired)."""
    model_config = ConfigDict(extra="forbid")

    id: UUID
    timestamp: datetime
    result: Result
    violation_type: str = Field(min_length=1, max_length=120)
    confidence: float = Field(ge=0.0, le=1.0)
    frame_thumb_b64: Optional[str] = None
    source: str = Field(default="gate-1", min_length=1, max_length=40)
    hardware_alert_fired: bool


class Student(BaseModel):
    """Identity typed by the guard (Tier 3) or read from an ID/COR (Tier 2)."""
    student_number: str
    first_name: str
    last_name: str

    @field_validator("first_name")
    @classmethod
    def _first(cls, v: str) -> str:
        return _name(v, "First name")

    @field_validator("last_name")
    @classmethod
    def _last(cls, v: str) -> str:
        return _name(v, "Last name")

    @field_validator("student_number")
    @classmethod
    def _num(cls, v: str) -> str:
        return _number(v)


class ReviewRequest(BaseModel):
    """POST /alerts/{id}/review. verified = identify the student (gate opens);
    dismissed = false alarm, the record and its snapshot are deleted (desktop parity)."""
    model_config = ConfigDict(extra="forbid")

    decision: Decision
    method: Optional[ReviewMethod] = None
    student: Optional[Student] = None
    reviewer: Optional[str] = Field(default=None, max_length=60)

    @model_validator(mode="after")
    def _verified_needs_identity(self):
        if self.decision == "verified" and (self.method is None or self.student is None):
            raise ValueError("A verified review needs method and student.")
        return self


class Record(BaseModel):
    """One row of the records table, as GET /alerts and the WS feed serve it.
    A record added by hand (Add new) has no event: result and confidence are null."""
    id: str                                   # the event's UUID, or "m-<n>" for a hand-added record
    timestamp: datetime
    log_date: str                             # YYYY-MM-DD   (date and time kept separate, thesis rule)
    log_time: str                             # HH:MM:SS
    source: str
    result: Optional[Result]
    violation_type: str
    confidence: Optional[float]
    frame_thumb_b64: Optional[str]
    hardware_alert_fired: bool
    status: Status
    method: Method
    student_number: str = ""
    first_name: str = ""
    last_name: str = ""
    reviewer: Optional[str] = None
    reviewed_at: Optional[datetime] = None


class Health(BaseModel):
    status: Literal["ok", "degraded"]
    db: Literal["ok", "down"]
    worker_last_seen: Optional[datetime]
    worker_connected: bool
    hardware_state: Optional[str] = None
    contract_version: int = 1
