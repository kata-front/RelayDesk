import asyncio
import logging

from app.core.config import settings
from app.core.logging import setup_logging
from app.database.database import Sessionlocal
from app.workers.outboxWorker import OutboxWorker
from app.workers.publisher import RabbitPublisher

logger = logging.getLogger(__name__)


async def main():
    setup_logging()

    logger.info("Starting outbox worker")
    publisher = RabbitPublisher(
        amqp_url=settings.amqp_url,
        exchange_name=settings.exchange_name,
    )
    await publisher.connect()

    worker = OutboxWorker(Sessionlocal, publisher)

    try:
        await worker.run()
    finally:
        await publisher.close()
        logger.info("Outbox worker stopped")


if __name__ == "__main__":
    asyncio.run(main())
