from __future__ import annotations

import json
import os

import redis
from fastapi import FastAPI
from fastapi.responses import JSONResponse

REDIS_URL = os.environ["REDIS_URL"]
client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/jobs")
def create_job(body: dict[str, str]) -> JSONResponse:
    job_id = body["id"]
    client.lpush("jobs", job_id)
    return JSONResponse({"id": job_id}, status_code=202)


@app.get("/api/v1/jobs")
def get_job(id: str) -> dict[str, object]:
    raw = client.get(f"result:{id}")
    if not raw:
        return {"status": "pending"}
    return json.loads(raw)
