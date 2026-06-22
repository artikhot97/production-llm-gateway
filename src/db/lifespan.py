from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.config.database import db_config  # ← Import the global instance
import logging

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # STARTUP: Initialize all resources

    try:
        logger.info("🚀 Starting application...")
        await db_config.initialize()  # ← Creates connection pool
        logger.info("✅ Application started")
        
        # Initialize cache

        # Initialize other resources if needed

        logger.info("✅ All resources initialized successfully")
    except Exception as e:
        logger.error(f"❌ Application failed to start: {e}")
        raise

    
    yield  # ← App runs here
    
    # SHUTDOWN: Cleanup all resources

    logger.info("🛑 Shutting down LLM Gateway...")
    try:
        
        logger.info("🛑 Shutting down application...")
        await db_config.close()  # ← Closes all connections gracefully
        logger.info("✅ Application shutdown complete")

        # Cleanup cache
        
        # Cleanup other resources if needed

        logger.info("✅ All resources cleaned up successfully")
    except Exception as e:
        logger.error(f"❌ Error during shutdown: {e}")
        raise
