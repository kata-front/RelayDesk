from uuid import uuid4


async def test_ticket_creates_outbox_event(client):
    response = await client.post(
        "/tickets/",
        json={
            "author_id": str(uuid4()),
            "operator_id": str(uuid4()),
            "title": "Test Ticket",
            "description": "Test Description",
        },
    )
    assert response.status_code == 201

    data = response.json()
    ticket_id = data["id"]

    ticket_event = await client.get(f"/tickets/{ticket_id}/events")
    assert ticket_event.status_code == 200
    assert len(ticket_event.json()) == 1
    assert ticket_event.json()[0]["event_type"] == "created"

    ticket_event_outbox = await client.get(f"/tickets/outbox/events/{ticket_id}")
    assert ticket_event_outbox.status_code == 200
    assert len(ticket_event_outbox.json()) == 1
    assert ticket_event_outbox.json()[0]["event_type"] == "ticket_created"
    assert ticket_event_outbox.json()[0]["payload"]["ticket_id"] == str(ticket_id)
    assert ticket_event_outbox.json()[0]["payload"]["event_type"] == "created"
