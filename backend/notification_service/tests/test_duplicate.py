from uuid import uuid4

from app.main import handleEvent
from fakes import fake_mock_message
from httpx import AsyncClient


async def test_duplicate_event(client: AsyncClient):
    user_id = uuid4()
    ticket_id = uuid4()
    event_id = uuid4()

    msg = fake_mock_message(
        {
            "id": str(event_id),
            "event_type": "ticket.created",
            "ticket_id": str(ticket_id),
            "user_id": str(user_id),
            "created_at": "2025-01-01T00:00:00Z",
            "payload": {},
        }
    )

    await handleEvent(msg)

    msg.process.assert_called_once()
    msg.process.return_value.__aenter__.assert_awaited_once()
    msg.process.return_value.__aexit__.assert_awaited_once()

    notifs = await client.get(f"/notifications/{user_id}")
    assert notifs.status_code == 200
    assert len(notifs.json()) == 1

    await handleEvent(msg)

    notifs = await client.get(f"/notifications/{user_id}")
    assert notifs.status_code == 200
    assert len(notifs.json()) == 1
