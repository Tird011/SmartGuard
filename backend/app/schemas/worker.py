"""WebSocket shapes (contract v1).

WS /worker  (gate worker <-> backend)
    backend -> worker : WorkerCommand
    worker  -> backend: WorkerStatus | ScanUpdate | Cameras | CommandResult
WS /alerts  (backend -> dashboard): FeedMessage
"""
from datetime import datetime
from typing import Any, List, Literal, Optional, Union
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

CommandType = Literal["open_gate", "start_scan", "stop_scan", "switch_camera", "list_cameras"]
FeedType = Literal["alert.new", "alert.updated", "alert.deleted", "scan.update", "worker.status"]


class WorkerCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: CommandType
    command_id: UUID
    alert_id: Optional[str] = None
    camera_index: Optional[int] = Field(default=None, ge=0, le=15)


class WorkerStatus(BaseModel):
    type: Literal["status"] = "status"
    hardware_state: Literal["disabled", "disconnected", "connected"]
    camera_index: int
    camera_ok: bool
    scanning: bool
    firmware: str = ""
    source: str = "gate-1"
    timestamp: datetime


class ScanUpdate(BaseModel):
    type: Literal["scan_update"] = "scan_update"
    alert_id: str
    student_number: str = ""
    first_name: str = ""
    last_name: str = ""
    review: bool = False
    confirmed: bool = False


class CameraInfo(BaseModel):
    index: int
    name: str = ""
    width: int = 0
    height: int = 0
    in_use: bool = False


class Cameras(BaseModel):
    type: Literal["cameras"] = "cameras"
    items: List[CameraInfo]


class CommandResult(BaseModel):
    type: Literal["command_result"] = "command_result"
    command_id: UUID
    ok: bool
    message: str = ""


WorkerMessage = Union[WorkerStatus, ScanUpdate, Cameras, CommandResult]


class FeedMessage(BaseModel):
    """Everything the dashboard receives on WS /alerts, in one envelope."""
    type: FeedType
    data: Any
