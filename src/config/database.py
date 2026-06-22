from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from .settings import DATABASE_URL, DATABASE_POOL_SIZE, DATABASE_MAX_OVERFLOW, DATABASE_ECHO
import logging

logger = logging.getLogger(__name__)


class DatabaseConfig:
    """Centralized database configuration"""

    def __init__(self, database_url: str, pool_size: int = 20):
        self.database_url = database_url
        self.pool_size = pool_size
        self._engine = None
        self._session_factory = None
    
    async def initialize(self):
        """Initialize database connection pool on startup"""
        try:
            

            self._engine = create_async_engine(
                self.database_url,
                pool_size=self.pool_size,
                max_overflow=DATABASE_MAX_OVERFLOW,
                pool_pre_ping=True,
                echo=DATABASE_ECHO,
                # pool_recycle=3600,  # Recycle connections every hour,
                # poolclass_="QueuePool"  # Use QueuePool for asyncpg
            )
            self._session_factory = async_sessionmaker(
                self._engine,
                expire_on_commit=False,
            )
            logger.info("Database connection pool initialized")
        except Exception as e:
            logger.error(f"Failed to initialize database connection pool: {e}")
            raise
    
    async def close(self) -> None:
        """Close all connections on shutdown"""
        if self._engine:
            await self._engine.dispose()
            logger.info("Database connection pool closed")
    
    def get_session_factory(self):
        """Get session factory"""
        if not self._session_factory:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        return self._session_factory
    

db_config = DatabaseConfig(
    database_url=DATABASE_URL,
    pool_size=DATABASE_POOL_SIZE,
) #global instance of DatabaseConfig