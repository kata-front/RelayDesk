import asyncio
from typing import Annotated
from uuid import UUID

import redis.exceptions
from app.core.depends import get_redis, get_sse_service, get_ticket_service
from app.core.logging import logger
from app.database.database import get_db
from app.models.models import OutboxEvent
from app.schemas import (
    OutboxEventReadSchema,
    TicketCreateSchema,
    TicketReadSchema,
    TicketUpdateSchema,
)
from app.services.redis import RedisService
from app.services.SSEservice import SSEService
from app.services.ticket import TicketService
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("/", response_model=TicketReadSchema, status_code=201)
async def create_tickets(
    payload: TicketCreateSchema,
    ticket_service: Annotated[TicketService, Depends(get_ticket_service)],
    redis_limiter: Annotated[RedisService, Depends(get_redis)],
):
    user_id = payload.author_id
    logger.info("Creating ticket for user %s", user_id)

    try:
        result = await redis_limiter.allow_request(user_id, 5, 60)
        is_allowed = result["allowed"]
        ttl = result["retry_after"]
    except (redis.exceptions.ConnectionError, redis.exceptions.TimeoutError):
        is_allowed = True
        ttl = None
        logger.warning("Redis connection error, allowing request")
    except redis.exceptions.RedisError:
        is_allowed = True
        ttl = None
        logger.warning("Redis error, allowing request")

    if not is_allowed:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded, try again in {ttl} seconds",
            headers={
                "Retry-After": str(ttl),
            },
        )

    return await ticket_service.create_ticket(payload)


@router.get("/")
async def get_tickets(
    ticket_service: Annotated[TicketService, Depends(get_ticket_service)],
):
    return await ticket_service.get_tickets()


@router.get("/{ticket_id}")
async def get_ticket(
    ticket_id: UUID,
    ticket_service: Annotated[TicketService, Depends(get_ticket_service)],
):
    return await ticket_service.get_ticket_by_id(ticket_id)


@router.patch("/{ticket_id}/status")
async def update_ticket(
    ticket_id: UUID,
    payload: TicketUpdateSchema,
    ticket_service: Annotated[TicketService, Depends(get_ticket_service)],
):
    return await ticket_service.update_ticket(ticket_id, payload)


@router.get("/{id}/events")
async def get_ticket_events(
    id: UUID,
    ticket_service: Annotated[TicketService, Depends(get_ticket_service)],
):
    return await ticket_service.get_ticket_events(id)


@router.get("/stream/{id}", response_class=EventSourceResponse)
async def get_ticket_stream_by_id(
    id: UUID,
    sse_service: Annotated[SSEService, Depends(get_sse_service)],
    request: Request,
):
    queue = await sse_service.subscribe(id)
    try:
        while not await request.is_disconnected():
            try:
                event = await asyncio.wait_for(queue.get(), 15)
            except TimeoutError:
                yield ServerSentEvent(comment="ping")
                continue
            yield ServerSentEvent(data=event.model_dump_json())
    finally:
        await sse_service.unsubscribe(id, queue)


@router.get("/outbox/events/{ticket_id}")
async def get_outbox_events(
    ticket_id: UUID, db: Annotated[AsyncSession, Depends(get_db)]
):
    stmt = select(OutboxEvent).where(
        OutboxEvent.payload["ticket_id"].astext == str(ticket_id)
    )
    result = await db.execute(stmt)
    result = result.scalars().all()
    return [OutboxEventReadSchema.model_validate(event) for event in result]
