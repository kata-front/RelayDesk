from app.core.config import settings
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

engine = create_async_engine(settings.database_url)
Sessionlocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db():
    async with Sessionlocal() as session:
        yield session
