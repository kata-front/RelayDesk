import json
from unittest.mock import AsyncMock, MagicMock


def fake_mock_message(body: dict):
    msg = MagicMock()
    msg.body = json.dumps(body).encode()

    process_cm = AsyncMock()
    process_cm.__aenter__ = AsyncMock(return_value=None)
    process_cm.__aexit__ = AsyncMock(return_value=False)
    msg.process.return_value = process_cm

    return msg
