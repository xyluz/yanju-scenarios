#!/bin/bash
set -e
printf '[' > /data/index.json
sep=""
for f in $(ls /data/uploads); do
  printf '%s"%s"' "$sep" "$f" >> /data/index.json
  sep=","
done
printf ']\n' >> /data/index.json
