#!/bin/bash
set -e
# shellcheck disable=SC1091
source /app/scripts/wait-for-db.sh
exec python -m uvicorn main:app --host 0.0.0.0 --port 8000
