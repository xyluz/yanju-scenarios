from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager

import pika
import redis
from fastapi import FastAPI
from fastapi.responses import JSONResponse

REDIS_URL = os.environ["REDIS_URL"]
AMQP_URL = os.environ["AMQP_URL"]
QUEUE = "registrations"

r = redis.Redis.from_url(REDIS_URL, decode_responses=True)


def _channel():
    params = pika.URLParameters(AMQP_URL)
    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE, durable=True)
    return connection, channel


@asynccontextmanager
async def lifespan(app: FastAPI):
    connection, channel = _channel()
    channel.close()
    connection.close()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/register")
def register(payload: dict) -> JSONResponse:
    email = str(payload["email"])
    connection, channel = _channel()
    channel.basic_publish(
        exchange="",
        routing_key=QUEUE,
        body=json.dumps({"email": email}),
        properties=pika.BasicProperties(delivery_mode=2),
    )
    connection.close()
    return JSONResponse({"status": "queued"}, status_code=202)


@app.get("/api/v1/notifications")
def notifications(email: str) -> list[dict[str, str]]:
    items = r.lrange(f"notifications:{email}", 0, -1)
    return [json.loads(item) for item in items]
