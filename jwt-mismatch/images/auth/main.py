from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from fastapi import FastAPI, HTTPException

PRIVATE_KEY = Path("/keys/private.pem").read_text()
DEMO_EMAIL = "demo@yanju.dev"
DEMO_PASSWORD = "demo"

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/login")
def login(payload: dict) -> dict[str, str]:
    if payload.get("email") != DEMO_EMAIL or payload.get("password") != DEMO_PASSWORD:
        raise HTTPException(status_code=401, detail="bad credentials")
    token = jwt.encode(
        {
            "sub": DEMO_EMAIL,
            "email": DEMO_EMAIL,
            "exp": datetime.now(timezone.utc) + timedelta(hours=2),
        },
        PRIVATE_KEY,
        algorithm="RS256",
    )
    return {"token": token}
