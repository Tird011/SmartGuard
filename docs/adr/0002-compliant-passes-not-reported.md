# 0002: Compliant passes are not reported

**Date:** 2026-12-08 · **Status:** Accepted

## Context
The desktop app opens the gate for a compliant student and records nothing. The web contract
template allowed `result: "compliant"`.

## Decision
Behaviour parity: the worker reports only flagged events (`violation`, `uncertain`).
`AlertEvent` rejects `"compliant"`.

## Consequences
No pass counts on the dashboard. Adding them later is a contract v2 change.
