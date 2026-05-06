"""
Controllership Central - Database Connection
Async SQLAlchemy setup with connection pooling
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.pool import NullPool, QueuePool
from typing import AsyncGenerator
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Create async engine
if settings.DATABASE_URL.startswith("postgresql"):
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.ENABLE_QUERY_LOGGING,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        pool_pre_ping=True,  # Verify connections before using
        pool_recycle=3600,  # Recycle connections after 1 hour
    )
elif settings.DATABASE_URL.startswith("mssql") or settings.DATABASE_URL.startswith("azure"):
    # Azure SQL Server configuration
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.ENABLE_QUERY_LOGGING,
        poolclass=QueuePool,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        pool_pre_ping=True,
    )
else:
    # SQLite or other databases
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.ENABLE_QUERY_LOGGING,
        poolclass=NullPool,  # No pooling for SQLite
    )

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base class for models
Base = declarative_base()


# Sync engine for Celery tasks (non-async)
# Convert async driver to sync driver
sync_db_url = settings.DATABASE_URL
if "+asyncpg" in sync_db_url:
    sync_db_url = sync_db_url.replace("+asyncpg", "+psycopg2")
elif "+aiomysql" in sync_db_url:
    sync_db_url = sync_db_url.replace("+aiomysql", "+pymysql")
elif "postgresql+asyncpg" in sync_db_url:
    sync_db_url = sync_db_url.replace("postgresql+asyncpg", "postgresql+psycopg2")
elif "+aiosqlite" in sync_db_url:
    sync_db_url = sync_db_url.replace("+aiosqlite", "")

# Create sync engine with appropriate configuration based on database type
if sync_db_url.startswith("sqlite"):
    # SQLite doesn't support connection pooling
    sync_engine = create_engine(
        sync_db_url,
        echo=settings.ENABLE_QUERY_LOGGING,
        poolclass=NullPool,
    )
else:
    # PostgreSQL, MySQL, SQL Server support pooling
    sync_engine = create_engine(
        sync_db_url,
        echo=settings.ENABLE_QUERY_LOGGING,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        pool_pre_ping=True,
        pool_recycle=3600,
    )

# Sync session factory for Celery
SyncSessionLocal = sessionmaker(
    sync_engine,
    class_=Session,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


def get_sync_session() -> Session:
    """
    Get sync database session for Celery tasks
    """
    return SyncSessionLocal()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency for FastAPI endpoints
    Provides database session and ensures cleanup
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {str(e)}")
            raise
        finally:
            await session.close()


async def init_db():
    """
    Initialize database
    Creates all tables if they don't exist
    """
    async with engine.begin() as conn:
        # Import all models here to ensure they're registered
        from app.models import (  # noqa: F401
            employee, site, activity, work_transition, issue, request, support
        )
        
        logger.info("Creating database tables...")
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created successfully")


async def close_db():
    """
    Close database connections
    """
    await engine.dispose()
    logger.info("Database connections closed")
