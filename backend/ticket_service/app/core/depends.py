from typing import Annotated

from app.core.config import settings
from app.database.database import get_db
from app.services.redis import RedisService
from app.services.SSEservice import SSEService
from app.services.ticket import TicketService
from app.services.ticket_event import TicketEventService
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

_redis_service = RedisService(settings.redis_url)
_sse_service = SSEService()


def get_redis():
    return _redis_service


def get_sse_service():
    return _sse_service


def get_ticket_event_service(db: Annotated[AsyncSession, Depends(get_db)]):
    return TicketEventService(db)


def get_ticket_service(
    db: Annotated[AsyncSession, Depends(get_db)],
    ticket_event_service: Annotated[
        TicketEventService, Depends(get_ticket_event_service)
    ],
    sse_service: Annotated[SSEService, Depends(get_sse_service)],
):
    return TicketService(db, ticket_event_service, sse_service)
