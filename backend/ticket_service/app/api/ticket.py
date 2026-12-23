from typing import Annotated, AsyncIterable
from uuid import UUID

from app.core.depends import get_ticket_service
from app.schemas import TicketCreateSchema, TicketEventReadSchema, TicketUpdateSchema
from app.services.ticket import TicketService
from fastapi import APIRouter, Depends
from fastapi.sse import EventSourceResponse

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("/")
async def create_tickets(
    payload: TicketCreateSchema,
    ticket_service: Annotated[TicketService, Depends(get_ticket_service)],
):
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


@router.get("/{id}/stream", response_class=EventSourceResponse)
async def get_ticket_stream(
    id: UUID,
    ticket_service: Annotated[TicketService, Depends(get_ticket_service)],
) -> AsyncIterable[TicketEventReadSchema]:
    ticket_events = await ticket_service.get_ticket_events(id)

    for event in ticket_events:
        yield event
