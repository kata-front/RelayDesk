import asyncio
from typing import Annotated
from uuid import UUID

from app.core.depends import get_sse_service, get_ticket_service
from app.schemas import TicketCreateSchema, TicketUpdateSchema
from app.services.SSEservice import SSEService
from app.services.ticket import TicketService
from fastapi import APIRouter, Depends, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("/")
async def create_tickets(
    request: Request,
    payload: TicketCreateSchema,
    ticket_service: Annotated[TicketService, Depends(get_ticket_service)],
):
    return await ticket_service.create_ticket(payload, request.app.state.exchange)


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
    request: Request,
    ticket_id: UUID,
    payload: TicketUpdateSchema,
    ticket_service: Annotated[TicketService, Depends(get_ticket_service)],
):
    return await ticket_service.update_ticket(
        ticket_id, payload, request.app.state.exchange
    )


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
