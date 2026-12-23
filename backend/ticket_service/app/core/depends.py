from typing import Annotated

from app.database.database import get_db
from app.services.ticket import TicketService
from app.services.ticket_event import TicketEventService
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession


def get_ticket_event_service(db: Annotated[AsyncSession, Depends(get_db)]):
    return TicketEventService(db)


def get_ticket_service(
    db: Annotated[AsyncSession, Depends(get_db)],
    ticket_event_service: Annotated[
        TicketEventService, Depends(get_ticket_event_service)
    ],
):
    return TicketService(db, ticket_event_service)
