from __future__ import annotations

import json
import subprocess
from pathlib import Path

from fastapi import FastAPI, File, UploadFile

UPLOADS = Path("/data/uploads")
INDEX = Path("/data/index.json")

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/uploads")
def uploads() -> list[str]:
    return json.loads(INDEX.read_text())


@app.post("/api/v1/uploads")
async def post_upload(file: UploadFile = File(...)) -> dict[str, bool]:
    dest = UPLOADS / (file.filename or "upload.bin")
    dest.write_bytes(await file.read())
    subprocess.run(["/bin/bash", "/app/scripts/index-uploads.sh"], check=True)
    return {"ok": True}
