from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager

import psycopg
import redis
from fastapi import FastAPI

DATABASE_URL = os.environ["DATABASE_URL"]
REDIS_URL = os.environ["REDIS_URL"]
CACHE_KEY = "catalog:v1"
CACHE_TTL = 60

r = redis.Redis.from_url(REDIS_URL)


def seed() -> None:
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS order_items ("
            "id int PRIMARY KEY, product_id int, qty int)"
        )
        count = conn.execute("SELECT count(*) FROM order_items").fetchone()[0]
        if count:
            return
        rows = [(i, (i % 50) + 1, (i % 7) + 1) for i in range(1, 10001)]
        conn.executemany(
            "INSERT INTO order_items (id, product_id, qty) VALUES (%s, %s, %s)",
            rows,
        )
        conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/catalog")
def catalog() -> list[dict[str, object]]:
    cached = r.get(CACHE_KEY)
    if cached:
        return json.loads(cached)
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute(
            "SELECT product_id, SUM(qty) AS units, COUNT(*) AS lines "
            "FROM order_items GROUP BY product_id ORDER BY product_id"
        ).fetchall()
    payload = [
        {"product_id": int(row[0]), "units": int(row[1]), "lines": int(row[2])}
        for row in rows
    ]
    r.setex(CACHE_KEY, CACHE_TTL, json.dumps(payload))
    return payload
