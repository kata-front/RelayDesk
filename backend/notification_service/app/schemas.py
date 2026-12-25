from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class NotificationReadSchema(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    message: str
    type: str
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationCreateSchema(BaseModel):
    user_id: UUID
    title: str
    message: str
    type: str
    is_read: bool

    model_config = ConfigDict(from_attributes=True)
