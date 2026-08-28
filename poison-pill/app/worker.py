from __future__ import annotations

import asyncio
import json
import os

import aio_pika
import redis

REDIS_URL = os.environ["REDIS_URL"]
AMQP_URL = os.environ["AMQP_URL"]
QUEUE = "registrations"


async def main() -> None:
    store = redis.Redis.from_url(REDIS_URL, decode_responses=True)
    connection = await aio_pika.connect_robust(AMQP_URL)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)
    queue = await channel.declare_queue(QUEUE, durable=True)
    async with queue.iterator() as iterator:
        async for message in iterator:
            payload = json.loads(message.body)
            email = payload["email"]
            store.lpush(
                f"notifications:{email}",
                json.dumps({"message": "welcome", "email": email}),
            )
            await message.ack()


if __name__ == "__main__":
    asyncio.run(main())
