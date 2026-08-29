#!/bin/bash
set -e
cat <<EOF > /app/runtime.json
{"public_host": "$PUBLIC_HOST", "currency": "$USD"}
EOF
exec python -m uvicorn main:app --host 0.0.0.0 --port 8000
