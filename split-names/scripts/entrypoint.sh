#!/bin/bash
set -e
/app/scripts/index-uploads.sh
exec python -m uvicorn main:app --host 0.0.0.0 --port 8000
