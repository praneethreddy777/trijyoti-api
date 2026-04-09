from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)
from typing import AsyncGenerator
from app.core.config import settings

# Convert DATABASE_URL to async version
# postgresql:// becomes postgresql+asyncpg://
ASYNC_URL = settings.DATABASE_URL.replace(
    "postgresql://",
    "postgresql+asyncpg://"
)

# Create async engine
async_engine = create_async_engine(
    ASYNC_URL,
    echo=settings.DEBUG,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

async def connect_db():
    async with async_engine.begin() as conn:
        await conn.run_sync(lambda c: None)
    print("PostgreSQL connected via SQLAlchemy")

async def disconnect_db():
    await async_engine.dispose()
    print("PostgreSQL disconnected")

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency injection.
    Use in any endpoint that needs database access:

    @router.get("/example")
    async def example(db: AsyncSession = Depends(get_db)):
        result = await db.execute(select(User))
        return result.scalars().all()
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()