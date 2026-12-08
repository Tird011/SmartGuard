# 0001: The gate worker runs on Windows, outside Docker

**Date:** 2026-12-08 · **Status:** Accepted

## Context
The worker needs the USB webcam and the ESP32's COM port. Docker Desktop on Windows cannot pass
either into a container (USB passthrough needs a Linux host or usbipd-win inside WSL 2).

## Decision
`worker/` runs directly on the gate laptop (`python -m worker`). Only the backend, Postgres and the
dashboard run in Docker Compose.

## Alternatives
- Worker in Docker with `--device` passthrough: works only on a Linux host. Kept as an option in
  `compose.linux.yaml`, not the default.
- usbipd-win + WSL 2: extra setup for a single-station checkpoint, fragile across reboots.

## Consequences
- The checkpoint keeps working when Docker, the backend or Postgres is down.
- Two processes to start; the Makefile / `tasks.ps1` starts both.
