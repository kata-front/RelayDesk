from uuid import UUID

from app.core.enums import TicketStatus
from app.models.models import TicketEvent
from sqlalchemy import select


class TicketEventService:
    def __init__(self, db):
        self.db = db

    async def notify_ticket_create(self, ticket_id: UUID):
        new_event = TicketEvent(ticket_id=ticket_id, event_type="created", payload={})
        self.db.add(new_event)
        await self.db.commit()
        await self.db.refresh(new_event)
        return new_event

    async def notify_ticket_update(self, ticket_id: UUID, ticket_status: TicketStatus):
        new_event = TicketEvent(
            ticket_id=ticket_id, event_type="updated", payload={"status": ticket_status}
        )
        self.db.add(new_event)
        await self.db.commit()
        await self.db.refresh(new_event)
        return new_event

    async def get_events(self, ticket_id: UUID):
        cnt = await self.db.execute(
            select(TicketEvent).where(TicketEvent.ticket_id == ticket_id)
        )
        return cnt.scalars().all()
