from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/fsd_db"
    redis_url: str = "redis://localhost:6379/0"
    seed_count: int = 100_000

    model_config = {"env_file": ".env"}


settings = Settings()
