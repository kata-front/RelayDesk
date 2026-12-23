from uuid import UUID

from app.models.models import Ticket
from app.schemas import (
    TicketCreateSchema,
    TicketEventReadSchema,
    TicketReadSchema,
    TicketUpdateSchema,
)
from app.services.ticket_event import TicketEventService
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class TicketService:
    def __init__(self, db: AsyncSession, ticket_event_service: TicketEventService):
        self.db = db
        self.ticket_event_service = ticket_event_service

    async def get_tickets(self):
        cnt = select(Ticket)
        result = await self.db.scalars(cnt)
        result = result.all()

        return [TicketReadSchema.model_validate(ticket) for ticket in result]

    async def get_ticket_by_id(self, ticket_id: UUID):
        ticket = await self.db.get(Ticket, ticket_id)
        return TicketReadSchema.model_validate(ticket)

    async def create_ticket(self, payload: TicketCreateSchema):
        new_task = Ticket(**payload.model_dump())
        self.db.add(new_task)

        await self.db.commit()
        await self.db.refresh(new_task)

        await self.ticket_event_service.notify_ticket_create(new_task.id)

        return TicketReadSchema.model_validate(new_task)

    async def update_ticket(self, ticket_id: UUID, payload: TicketUpdateSchema):
        ticket = await self.db.get(Ticket, ticket_id)

        if ticket is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND)

        if payload.status:
            ticket.status = payload.status

        await self.db.commit()
        await self.db.refresh(ticket)

        await self.ticket_event_service.notify_ticket_update(ticket.id, ticket.status)

        return TicketReadSchema.model_validate(ticket)

    async def get_ticket_events(self, ticket_id: UUID):
        result = await self.ticket_event_service.get_events(ticket_id)
        return [
            TicketEventReadSchema.model_validate(ticket_event)
            for ticket_event in result
        ]
