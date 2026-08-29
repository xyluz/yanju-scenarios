from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()


def _proxy_ok(request: Request) -> bool:
    host = (request.headers.get("host") or "").lower()
    proto = (request.headers.get("x-forwarded-proto") or "").lower()
    host_ok = host.startswith("127.0.0.1") or host.startswith("localhost")
    return host_ok and proto == "https"


@app.middleware("http")
async def edge_guard(request: Request, call_next):
    if request.url.path != "/health" and not _proxy_ok(request):
        return JSONResponse({"detail": "Invalid proxy headers"}, status_code=400)
    return await call_next(request)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/status")
def status() -> dict[str, object]:
    return {"ok": True, "runtime": "python"}
