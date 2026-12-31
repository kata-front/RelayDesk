import asyncio

from app.database.database import Sessionlocal
from app.workers.outboxWorker import OutboxWorker
from app.workers.publisher import RabbitPublisher


async def main():
    publisher = RabbitPublisher(
        amqp_url="amqp://relay:relay@localhost:5672/",
        exchange_name="ticket_events",
    )
    await publisher.connect()

    worker = OutboxWorker(Sessionlocal, publisher)

    try:
        await worker.run()
    finally:
        await publisher.close()


if __name__ == "__main__":
    asyncio.run(main())
