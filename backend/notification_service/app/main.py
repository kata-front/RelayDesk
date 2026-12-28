from contextlib import asynccontextmanager

from app.api.notif import router
from app.core.config import settings
from app.database.database import SessionLocal
from app.models.models import Notification
from app.schemas import EventSchema
from app.services.rabbitmq import connect_rabbitmq, declare_exchange, declare_queue
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.dialects.postgresql import insert


async def handleEvent(message):
    async with message.process(), SessionLocal() as session:
        print("Received message:", message.body)
        event = EventSchema.model_validate_json(message.body)

        stmt = (
            insert(Notification)
            .values(
                event_id=event.event_id,
                user_id=event.payload["user_id"],
                type=event.payload["event_type"],
            )
            .on_conflict_do_nothing(index_elements=["event_id"])
        )

        await session.execute(stmt)
        await session.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    connection = await connect_rabbitmq(settings.rabbitmq_url)
    channel = await connection.channel()
    exchange = await declare_exchange(channel)
    queue = await declare_queue(channel, exchange)

    await queue.consume(handleEvent)
    yield
    await connection.close()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
