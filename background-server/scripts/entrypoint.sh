#!/bin/bash
set -e
# Prefer exec so the app is PID 1; bind must be reachable from the published port.
exec python -m uvicorn main:app --host 127.0.0.1 --port 8000
