from collections.abc import AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import async_session_factory

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency Injection для FastAPI.
    Открывает сессию, передаёт в эндпоинт, гарантирует закрытие.
    При ошибке в роуте автоматически делает ROLLBACK.
    """
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()