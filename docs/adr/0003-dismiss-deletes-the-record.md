# 0003: Dismiss deletes the record

**Date:** 2026-12-08 · **Status:** Accepted

## Context
On the desktop, Dismiss (false alarm) deletes the Pending record and its snapshot.

## Decision
`POST /alerts/{id}/review` with `decision: "dismissed"` deletes the record and pushes
`alert.deleted`. Dismissed alerts therefore do not appear in `GET /alerts`.

## Consequences
Acceptance test 5 checks dismiss as "gone from GET /alerts", not "stored as dismissed".
No audit trail of false alarms, same as the desktop version.
