import json

import aio_pika
from aio_pika.abc import AbstractRobustChannel, AbstractRobustExchange


async def connect_rabbitmq(url: str) -> aio_pika.RobustConnection:
    connection = await aio_pika.connect_robust(url)
    return connection


async def declare_exchange(channel: AbstractRobustChannel) -> AbstractRobustExchange:
    return await channel.declare_exchange(
        name="ticket_events", type=aio_pika.ExchangeType.DIRECT, durable=True
    )


async def publish_json(
    exchange: AbstractRobustExchange, routing_key: str, message: dict
):
    await exchange.publish(
        aio_pika.Message(
            body=json.dumps(message).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        ),
        routing_key=routing_key,
    )
