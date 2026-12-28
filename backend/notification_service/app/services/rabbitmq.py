import aio_pika
from aio_pika.abc import AbstractRobustChannel, AbstractRobustExchange
from app.core.config import settings


async def connect_rabbitmq(url: str):
    return await aio_pika.connect_robust(url)


async def declare_exchange(channel: AbstractRobustChannel):
    exchange = await channel.declare_exchange(
        "ticket_events", aio_pika.ExchangeType.DIRECT, durable=True
    )
    return exchange


async def declare_queue(
    channel: AbstractRobustChannel, exchange: AbstractRobustExchange
):
    queue = await channel.declare_queue(
        "notif.ticket_event",
        durable=True,
    )
    await queue.bind(exchange, settings.ticket_events_exchange_key)
    return queue
