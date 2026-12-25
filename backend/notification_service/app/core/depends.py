from typing import Annotated

from app.database.database import get_db
from app.services.notifs_service import (
    NotificationsService,
)
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession


def get_notification_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> NotificationsService:
    return NotificationsService(db)
