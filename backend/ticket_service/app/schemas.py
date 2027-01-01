from datetime import datetime
from typing import Any
from uuid import UUID

from app.core.enums import TicketStatus
from pydantic import BaseModel, ConfigDict


class TicketEventReadSchema(BaseModel):
    id: UUID
    ticket_id: UUID
    user_id: UUID
    event_type: str
    payload: dict[str, Any]

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketReadSchema(BaseModel):
    id: UUID
    author_id: UUID
    operator_id: UUID
    title: str
    description: str
    status: TicketStatus
    priority: int

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketCreateSchema(BaseModel):
    author_id: UUID
    operator_id: UUID
    title: str
    description: str
    priority: int | None = None

    model_config = ConfigDict(from_attributes=True)


class TicketUpdateSchema(BaseModel):
    status: TicketStatus | None = None

    model_config = ConfigDict(from_attributes=True)


class OutboxEventReadSchema(BaseModel):
    id: UUID
    event_type: str
    payload: dict[str, Any]

    created_at: datetime

    published_at: datetime | None = None
    attempts: int | None = None
    next_retry_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
