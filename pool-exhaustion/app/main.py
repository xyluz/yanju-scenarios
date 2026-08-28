from __future__ import annotations

import os
from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI, HTTPException

DATABASE_URL = os.environ["DATABASE_URL"]
pool: asyncpg.Pool | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global pool
    pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=20)
    async with pool.acquire() as conn:
        await conn.execute(
            "CREATE TABLE IF NOT EXISTS items (id int PRIMARY KEY, name text)"
        )
        await conn.execute(
            "INSERT INTO items (id, name) VALUES (1, 'widget'), (2, 'gadget') "
            "ON CONFLICT DO NOTHING"
        )
    yield
    await pool.close()


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/items")
async def items() -> list[dict[str, object]]:
    assert pool is not None
    conn = await pool.acquire()
    rows = await conn.fetch("SELECT id, name FROM items ORDER BY id")
    await pool.release(conn)
    return [dict(row) for row in rows]


@app.get("/api/v1/report")
async def report(id: str = "ok") -> dict[str, str]:
    assert pool is not None
    conn = await pool.acquire()
    if id == "bad":
        raise HTTPException(status_code=500, detail="report failed")
    await conn.fetchval("SELECT 1")
    await pool.release(conn)
    return {"status": "ok"}
