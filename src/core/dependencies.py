# FastAPI dependencies (db sessions, auth, etc.)


from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.config.database import db_config  # ← Import the global instance

async def get_db_session() -> AsyncSession:
    """
    FastAPI dependency that provides a database session.
    
    Called automatically for each request.
    Handles cleanup automatically.
    """
    session_factory = db_config.get_session_factory()
    async with session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise