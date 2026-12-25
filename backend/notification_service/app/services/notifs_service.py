from uuid import UUID

from app.models.models import Notification
from app.schemas import NotificationCreateSchema
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class NotificationsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_notification(self, notification_data: NotificationCreateSchema):
        new_notification = Notification(**notification_data.model_dump())
        self.db.add(new_notification)
        await self.db.commit()
        await self.db.refresh(new_notification)
        return new_notification

    async def get_notifications(self, user_id: UUID):
        notification = await self.db.execute(
            select(Notification).where(Notification.user_id == user_id)
        )
        return notification.scalars().all()
