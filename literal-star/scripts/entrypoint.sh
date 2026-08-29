#!/bin/bash
set -e
/app/scripts/import-orders.sh
exec python -m uvicorn main:app --host 0.0.0.0 --port 8000
