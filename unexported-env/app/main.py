from __future__ import annotations

import os

import psycopg
from fastapi import FastAPI, HTTPException

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://app:yanju@127.0.0.1:5432/yanju",
)

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/items")
def items() -> list[dict[str, object]]:
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id, name FROM items ORDER BY id")
                rows = cur.fetchall()
        return [{"id": row[0], "name": row[1]} for row in rows]
    except Exception as exc:
        raise HTTPException(status_code=500, detail="database error") from exc
