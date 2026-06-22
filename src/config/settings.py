from dotenv import load_dotenv
import os

load_dotenv()


ENV: str = os.getenv("ENV", "local")

# Database settings
DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:root@localhost:5432/llm_gateway")
DATABASE_POOL_SIZE: int = int(os.getenv("DATABASE_POOL_SIZE", 20))
DATABASE_MAX_OVERFLOW: int = int(os.getenv("DATABASE_MAX_OVERFLOW", 10))
DATABASE_ECHO: bool = os.getenv("DATABASE_ECHO", "false").lower() == "true"