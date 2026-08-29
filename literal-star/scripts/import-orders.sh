#!/bin/bash
set -e
echo '[]' > /data/orders.json
for f in /data/drop/*.csv; do
  [ -f "$f" ] || continue
  python3 - <<PY
import csv, json, pathlib
rows = []
with open("$f", newline="") as fh:
    for row in csv.DictReader(fh):
        rows.append({"id": row["id"], "name": row["name"]})
pathlib.Path("/data/orders.json").write_text(json.dumps(rows))
PY
done
