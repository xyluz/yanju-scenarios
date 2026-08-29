#!/bin/bash
set -e
if [ -f /var/run/worker.pid ]; then
  echo "worker already running"
  exit 1
fi
echo $$ > /var/run/worker.pid
while true; do
  id="$(redis-cli -u "$REDIS_URL" LPOP jobs)"
  if [ -n "$id" ]; then
    redis-cli -u "$REDIS_URL" SET "result:$id" '{"ok":true}'
  else
    sleep 1
  fi
done
