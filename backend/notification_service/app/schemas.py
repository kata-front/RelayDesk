from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class NotificationReadSchema(BaseModel):
    id: UUID
    user_id: UUID
    type: str
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationCreateSchema(BaseModel):
    user_id: UUID
    type: str
    is_read: bool

    model_config = ConfigDict(from_attributes=True)


class EventType(str, Enum):
    ticket_created = "ticket_created"
    ticket_updated = "ticket_updated"
    ticket_deleted = "ticket_deleted"


class EventSchema(BaseModel):
    id: UUID
    user_id: UUID
    ticket_id: UUID
    payload: dict
    event_type: str

    model_config = ConfigDict(from_attributes=True)
