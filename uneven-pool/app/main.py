from __future__ import annotations

import os
import time

from fastapi import FastAPI

INSTANCE = os.environ.get("INSTANCE", "a")

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/work")
def work() -> dict[str, object]:
    if INSTANCE == "c":
        time.sleep(5)
    return {"ok": True, "instance": INSTANCE}
