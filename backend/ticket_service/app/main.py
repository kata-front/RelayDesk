from contextlib import asynccontextmanager

from app.api.ticket import router as ticket_router
from app.core.config import settings
from app.services.rabbitmq_service import connect_rabbitmq, declare_exchange
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    connection = await connect_rabbitmq(settings.rabbitmq_url)
    channel = await connection.channel()
    exchange = await declare_exchange(channel)
    app.state.exchange = exchange
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(ticket_router)
