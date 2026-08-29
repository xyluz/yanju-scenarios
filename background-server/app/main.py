from __future__ import annotations

from fastapi import FastAPI

ITEMS = [{"id": 1, "name": "widget"}, {"id": 2, "name": "gadget"}]

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/items")
def items() -> list[dict[str, object]]:
    return ITEMS
