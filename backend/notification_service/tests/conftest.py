import app.main as main_module
import psycopg
import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from app.core.config import settings
from app.database.database import get_db
from app.main import app
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine


@pytest_asyncio.fixture()
async def async_engine():
    eng = create_async_engine(settings.test_database_url)
    yield eng
    await eng.dispose()


@pytest.fixture()
def session_factory(async_engine):
    return async_sessionmaker(bind=async_engine, expire_on_commit=False)


@pytest.fixture()
async def client(session_factory):
    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture(scope="session", autouse=True)
def apply_migrations():
    with psycopg.connect(
        settings.test_sync_database_url.replace(
            "postgresql+psycopg://", "postgresql://"
        )
    ) as conn:
        conn.execute("DROP SCHEMA public CASCADE;")
        conn.execute("CREATE SCHEMA public;")

    cfg = Config("alembic.ini")
    cfg.attributes["db"] = "test"
    command.upgrade(cfg, "head")
    yield


@pytest.fixture(autouse=True)
def patch_session_local(session_factory, monkeypatch):
    monkeypatch.setattr(main_module, "SessionLocal", session_factory)
