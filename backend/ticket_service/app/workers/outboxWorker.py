import asyncio
from datetime import timedelta

from app.models.models import OutboxEvent
from app.workers.publisher import RabbitPublisher
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

BASE_BACKOFF_SECONDS = 2
MAX_BACKOFF_SECONDS = 60


class OutboxWorker:
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        publisher: RabbitPublisher,
    ):
        self._session_factory = session_factory
        self._batch_size: int = 10
        self._publisher = publisher

    async def run(self):
        print("Outbox worker started")
        while True:
            try:
                processed = await self._process_batch()
            except Exception:  # noqa: BLE001
                processed = 0

            if processed == 0:
                await asyncio.sleep(1)

    async def _process_batch(self):
        async with self._session_factory() as session, session.begin():
            result = await session.execute(
                select(OutboxEvent)
                .where(
                    OutboxEvent.published_at.is_(None),
                    or_(
                        OutboxEvent.next_retry_at.is_(None),
                        OutboxEvent.next_retry_at <= func.now(),
                    ),
                )
                .order_by(OutboxEvent.created_at.asc())
                .limit(self._batch_size)
                .with_for_update(skip_locked=True)
            )
            events = result.scalars().all()
            if not events:
                return 0

            for event in events:
                try:
                    print(f"Publishing event {event.payload}")
                    await self._publisher.publish(event.payload, event.id)
                    event.published_at = func.now()
                except Exception:  # noqa: BLE001
                    event.attempts += 1
                    backoff = min(
                        MAX_BACKOFF_SECONDS,
                        BASE_BACKOFF_SECONDS**event.attempts,
                    )
                    event.next_retry_at = func.now() + timedelta(seconds=backoff)
            return len(events)
