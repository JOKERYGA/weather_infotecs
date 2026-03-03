import pytest
import httpx
from asgi_lifespan import LifespanManager

from src.main import app


@pytest.fixture
async def ac():
    """
    LifespanManager теперь уже надеюсь пожалуйста господи запустись lifespan.
    """
    transport = httpx.ASGITransport(app=app)

    async with LifespanManager(app):
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            yield client
