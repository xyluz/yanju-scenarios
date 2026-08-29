#!/bin/bash
host=127.0.0.1
port=5432
for _ in 1 2 3 4 5; do
  (echo >/dev/tcp/"$host"/"$port") && break
  sleep 1
done
export DATABASE_URL="postgresql://app:yanju@${host}:5432/yanju"
