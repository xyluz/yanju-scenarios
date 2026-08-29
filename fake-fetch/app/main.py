from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/settings")
def settings() -> dict[str, str]:
    return json.loads(Path("/app/settings.json").read_text())
