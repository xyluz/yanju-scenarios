from __future__ import annotations

from fastapi import FastAPI, Request

app = FastAPI()

ITEMS = [
    {"id": 1, "name": "widget"},
    {"id": 2, "name": "gadget"},
]

ANALYTICS: list[bytes] = []


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/items")
def items() -> list[dict[str, object]]:
    return ITEMS


@app.post("/api/v1/track")
async def track(request: Request) -> dict[str, int]:
    body = await request.body()
    ANALYTICS.append(body)
    return {"stored": len(ANALYTICS)}
