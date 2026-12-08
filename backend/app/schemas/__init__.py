"""Contract v1: every shape the backend accepts or sends. See worker/events.py."""
from app.schemas.alert import AlertEvent, Health, Record, ReviewRequest, Student
from app.schemas.worker import (CameraInfo, Cameras, CommandResult, FeedMessage, ScanUpdate,
                                WorkerCommand, WorkerMessage, WorkerStatus)

__all__ = ["AlertEvent", "Health", "Record", "ReviewRequest", "Student", "CameraInfo", "Cameras",
           "CommandResult", "FeedMessage", "ScanUpdate", "WorkerCommand", "WorkerMessage", "WorkerStatus"]
