from uuid import uuid4

from httpx import AsyncClient


async def test_create_ticket(client: AsyncClient):
    response = await client.post(
        "/tickets/",
        json={
            "author_id": str(uuid4()),
            "operator_id": str(uuid4()),
            "title": "Test",
            "description": "Test",
        },
    )
    assert response.status_code == 201

    ticket = response.json()
    assert ticket["title"] == "Test"
    assert ticket["description"] == "Test"
    ticket_id = ticket["id"]

    ticket_response = await client.get(f"/tickets/{ticket_id}")
    assert ticket_response.status_code == 200
    ticket = ticket_response.json()
    assert ticket["title"] == "Test"
    assert ticket["description"] == "Test"
