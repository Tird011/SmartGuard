// Contract v1. Mirrors worker/events.py and backend/app/schemas/. tests/test_contract.py checks they match.

export type Result = "violation" | "uncertain";
export type Status = "Pending" | "Auto-Verified" | "Manual Override";
export type Method = "AI" | "ID/COR Scan" | "Manual";
export type Decision = "verified" | "dismissed";
export type ReviewMethod = "ID/COR Scan" | "Manual";
export type HardwareState = "disabled" | "disconnected" | "connected";

/** POST /events, sent by the gate worker after the buzzer/LED already fired. */
export interface AlertEvent {
  id: string;
  timestamp: string;
  result: Result;
  violation_type: string;
  confidence: number;
  frame_thumb_b64: string | null;
  source: string;
  hardware_alert_fired: boolean;
}

/** One row of the records table (GET /alerts, WS feed). */
export interface Record {
  id: string;
  timestamp: string;
  log_date: string;
  log_time: string;
  source: string;
  result: Result | null;
  violation_type: string;
  confidence: number | null;
  frame_thumb_b64: string | null;
  hardware_alert_fired: boolean;
  status: Status;
  method: Method;
  student_number: string;
  first_name: string;
  last_name: string;
  reviewer: string | null;
  reviewed_at: string | null;
}

export interface Student {
  student_number: string;
  first_name: string;
  last_name: string;
}

/** POST /alerts/{id}/review */
export interface ReviewRequest {
  decision: Decision;
  method: ReviewMethod | null;
  student: Student | null;
  reviewer: string | null;
}

/** GET /health */
export interface Health {
  status: "ok" | "degraded";
  db: "ok" | "down";
  worker_last_seen: string | null;
  worker_connected: boolean;
  hardware_state: string | null;
  contract_version: number;
}

export interface WorkerStatus {
  type: "status";
  hardware_state: HardwareState;
  camera_index: number;
  camera_ok: boolean;
  scanning: boolean;
  firmware: string;
  source: string;
  timestamp: string;
}

export interface ScanUpdate {
  type: "scan_update";
  alert_id: string;
  student_number: string;
  first_name: string;
  last_name: string;
  review: boolean;
  confirmed: boolean;
}

export interface CameraInfo {
  index: number;
  name: string;
  width: number;
  height: number;
  in_use: boolean;
}

/** Everything the dashboard receives on WS /alerts. */
export type FeedMessage =
  | { type: "alert.new"; data: Record }
  | { type: "alert.updated"; data: Record }
  | { type: "alert.deleted"; data: { id: string } }
  | { type: "scan.update"; data: ScanUpdate }
  | { type: "worker.status"; data: WorkerStatus };
