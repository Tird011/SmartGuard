# 0005: The gate is driven by the local decision

**Date:** 2026-12-08 · **Status:** Accepted

## Decision
The worker fires PASS/WARN on the ESP32 from its own decision first, then publishes the event.
Dashboard actions that move the gate (verify, Open Gate, start scan) are commands sent to the
worker over `WS /worker`; the backend never touches the serial port. If the backend is
unreachable the worker logs, keeps running and retries the event.

## Consequences
The worker keeps its local SQLite records as the offline buffer (the desktop behaviour), and
replays unsent events when the backend returns (Phase 2).
