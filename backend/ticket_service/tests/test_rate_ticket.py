import asyncio
from collections import Counter
from uuid import UUID, uuid4

from httpx import AsyncClient


async def test_concurrent_rate_limit(client: AsyncClient):
    author_id = uuid4()

    async def create_ticket():
        return await client.post(
            "/tickets/",
            json={
                "author_id": str(author_id),
                "operator_id": str(uuid4()),
                "title": "test_rate_limit",
                "description": "test_rate_limit",
            },
        )

    responses = await asyncio.gather(*[create_ticket() for _ in range(20)])
    statuses = Counter(r.status_code for r in responses)

    assert statuses[201] == 5
    assert statuses[429] == 15

    for resp in responses:
        if resp.status_code == 429:
            assert resp.headers.get("Retry-After") is not None


async def test_rate_limit_independent_users(client: AsyncClient):
    author_id1 = uuid4()
    author_id2 = uuid4()

    async def create_ticket(user_id: UUID):
        return await client.post(
            "/tickets/",
            json={
                "author_id": str(user_id),
                "operator_id": str(uuid4()),
                "title": "test_rate_limit",
                "description": "test_rate_limit",
            },
        )

    await asyncio.gather(*[create_ticket(author_id1) for _ in range(10)])

    response_2 = await client.post(
        "/tickets/",
        json={
            "author_id": str(author_id2),
            "operator_id": str(uuid4()),
            "title": "test_rate_limit",
            "description": "test_rate_limit",
        },
    )

    assert response_2.status_code == 201
