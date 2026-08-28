from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

ITEMS = [
    {"id": 1, "name": "widget"},
    {"id": 2, "name": "gadget"},
]


@app.middleware("http")
async def host_guard(request: Request, call_next):
    if request.url.path != "/health":
        host = (request.headers.get("host") or "").lower()
        if not (host.startswith("127.0.0.1") or host.startswith("localhost")):
            return JSONResponse({"detail": "Invalid host header"}, status_code=400)
    return await call_next(request)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/items")
def items() -> list[dict[str, object]]:
    return ITEMS


@app.post("/api/v1/upload")
async def upload(request: Request) -> dict[str, object]:
    body = await request.body()
    return {"ok": True, "bytes": len(body)}
