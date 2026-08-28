#!/bin/sh
set -e
docker compose -p yanju-poison-pill exec -T api python -c "
import pika
params = pika.URLParameters('amqp://guest:guest@rabbitmq:5672/')
connection = pika.BlockingConnection(params)
channel = connection.channel()
channel.queue_declare(queue='registrations', durable=True)
channel.basic_publish(exchange='', routing_key='registrations', body=b'not-json{{{')
connection.close()
"
