from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from typing import AsyncGenerator
import asyncio

from app.core.config import settings

# Создание синхронного движка для миграций
engine = create_engine(
    str(settings.DATABASE_URL),
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# Создание асинхронного движка для приложения
async_engine = create_async_engine(
    str(settings.DATABASE_URL).replace("postgresql://", "postgresql+asyncpg://"),
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    echo=settings.DEBUG,
)

# Создатели сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
AsyncSessionLocal = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Базовый класс для моделей
Base = declarative_base()


# Зависимость для получения асинхронной сессии базы данных
async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# Зависимость для получения синхронной сессии базы данных (для миграций)
def get_session():
    session = SessionLocal()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


# Initialize database
async def init_db():
    """Инициализация таблиц базы данных"""
    async with async_engine.begin() as conn:
        # Импорт всех моделей для регистрации
        from app.models import user, product, order, category, transaction  # noqa
        
        # Создание всех таблиц
        await conn.run_sync(Base.metadata.create_all)


# Close database connections
async def close_db():
    """Закрытие соединений базы данных"""
    await async_engine.dispose()