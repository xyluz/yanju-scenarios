#!/bin/bash
set -e
export PGPASSWORD=yanju
psql -h 127.0.0.1 -U app -d yanju -f /app/schema.sql | tee /tmp/migrate.log
