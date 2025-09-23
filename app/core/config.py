from pydantic_settings import BaseSettings, SettingsConfigDict


class Base(BaseSettings):
    model_config = SettingsConfigDict(
        env_file="././.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


class Settings(Base):
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5433/orgs"
    API_KEY: str = "dev-secret-key"
    APP_NAME: str = "Org Directory API"
    APP_HOST: str = '"0.0.0.0"'
    APP_PORT: int = 8000


class Config:
    env_file = ".env"


settings: Settings = Settings()
