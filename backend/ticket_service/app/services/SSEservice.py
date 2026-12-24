import asyncio
from uuid import UUID

from app.schemas import TicketEventReadSchema


class SSEService:
    def __init__(self):
        self.subscriptions: dict[UUID, list[asyncio.Queue]] = {}

    async def subscribe(self, ticket_id: UUID):
        print(f"[SSE] subscribe: self={id(self)}, ticket={ticket_id}")
        queue = asyncio.Queue()
        self.subscriptions.setdefault(ticket_id, []).append(queue)

        return queue

    async def publish(self, ticket_id: UUID, data: TicketEventReadSchema):
        print(
            f"[SSE] publish:   self={id(self)}, ticket={ticket_id}, subs={list(self.subscriptions.keys())}"
        )
        queues = self.subscriptions.get(ticket_id)

        if not queues:
            return

        for queue in queues:
            await queue.put(data)

    async def unsubscribe(self, ticket_id: UUID, queue: asyncio.Queue):
        queues = self.subscriptions.get(ticket_id)
        if not queues:
            return
        queues.remove(queue)
