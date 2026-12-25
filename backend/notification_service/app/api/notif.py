from typing import Annotated
from uuid import UUID

from app.core.depends import get_notification_service
from app.schemas import (
    NotificationCreateSchema,
    NotificationReadSchema,
)
from app.services.notifs_service import NotificationsService
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/{user_id}")
async def get_notifs(
    user_id: UUID,
    notification_service: Annotated[
        NotificationsService, Depends(get_notification_service)
    ],
):
    notifs = await notification_service.get_notifications(user_id)
    return [NotificationReadSchema.model_validate(notif) for notif in notifs]


@router.post("/")
async def create_notifs(
    payload: NotificationCreateSchema,
    notification_service: Annotated[
        NotificationsService, Depends(get_notification_service)
    ],
):
    notif = await notification_service.create_notification(payload)
    return NotificationReadSchema.model_validate(notif)
