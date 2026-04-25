from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@postgres:5432/tracking"
    REDIS_URL: str = "redis://redis:6379/0"
    SESSION_TIMEOUT_SECONDS: int = 1800
    CLEANUP_INTERVAL_SECONDS: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()