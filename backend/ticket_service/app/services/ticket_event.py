from uuid import UUID

from app.core.enums import TicketStatus
from app.models.models import TicketEvent
from sqlalchemy import select


class TicketEventService:
    def __init__(self, db):
        self.db = db

    async def notify_ticket_create(self, ticket_id: UUID, user_id: UUID):
        new_event = TicketEvent(
            ticket_id=ticket_id,
            user_id=user_id,
            event_type="created",
            payload={"status": "created"},
        )
        self.db.add(new_event)
        await self.db.flush()
        return new_event

    async def notify_ticket_update(
        self, ticket_id: UUID, ticket_status: TicketStatus, user_id: UUID
    ):
        new_event = TicketEvent(
            ticket_id=ticket_id,
            user_id=user_id,
            event_type="updated",
            payload={"status": ticket_status.value},
        )
        self.db.add(new_event)
        await self.db.flush()
        return new_event

    async def get_events(self, ticket_id: UUID):
        cnt = await self.db.execute(
            select(TicketEvent).where(TicketEvent.ticket_id == ticket_id)
        )
        return cnt.scalars().all()
