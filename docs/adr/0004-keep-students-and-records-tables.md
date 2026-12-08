# 0004: Postgres keeps the students + records schema

**Date:** 2026-12-08 · **Status:** Accepted

## Context
The thesis design uses two tables: `students` (first and last name separate) and `records`
(date and time separate), mapping 1:1 to the audit table and the PDF/Excel sheet. The web template
proposed one `alerts` table without student identity.

## Decision
Port `students` + `records` to SQLAlchemy and Alembic. `records` gains the event columns:
`event_id` (UUID), `source`, `result`, `confidence`, `frame_thumb_b64`, `hardware_alert_fired`,
`reviewer`, `reviewed_at`. The API calls a record an alert. Portable types only, so the same
models run on SQLite; `DATABASE_URL` is the only switch.

## Consequences
Records, edit, Add new and PDF/Excel export keep working unchanged in meaning.
