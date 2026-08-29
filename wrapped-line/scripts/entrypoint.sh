#!/bin/bash
set -e
/app/scripts/migrate.sh || true
exec python -m uvicorn main:app --host 0.0.0.0 --port 8000
