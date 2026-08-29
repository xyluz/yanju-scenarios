from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/orders")
def orders() -> list[dict[str, str]]:
    return json.loads(Path("/data/orders.json").read_text())
