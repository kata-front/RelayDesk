import json
from uuid import UUID

import aio_pika
from aio_pika.abc import AbstractConnection, AbstractExchange
from app.core.config import settings


class RabbitPublisher:
    def __init__(self, amqp_url: str, exchange_name: str):
        self._amqp_url = amqp_url
        self._exchange_name = exchange_name
        self._connection: AbstractConnection | None = None
        self._exchange: AbstractExchange | None = None

    async def connect(self) -> None:
        self._connection = await aio_pika.connect_robust(self._amqp_url)
        channel = await self._connection.channel(
            publisher_confirms=True, on_return_raises=True
        )

        self._exchange = await channel.declare_exchange(
            self._exchange_name, type=aio_pika.ExchangeType.DIRECT, durable=True
        )

    async def close(self):
        if self._connection is not None:
            await self._connection.close()
            self._connection = None
            self._exchange = None

    async def publish(self, body: dict, message_id: UUID):
        if self._exchange is None:
            raise RuntimeError("Exchange not initialized. Call connect() first.")

        message = aio_pika.Message(
            body=json.dumps(body).encode(),
            message_id=str(message_id),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        await self._exchange.publish(
            message,
            routing_key=settings.ticket_events_exchange_key,
            mandatory=True,
        )
