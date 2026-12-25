from contextlib import asynccontextmanager

from app.api.notif import router
from app.core.config import settings
from app.services.rabbitmq import connect_rabbitmq, declare_exchange, declare_queue
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


async def handleEvent(message):
    async with message.process():
        print(message.body.decode(), flush=True)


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
