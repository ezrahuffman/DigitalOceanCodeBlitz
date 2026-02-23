from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    # Database
    database_url: str

    # App
    base_url: str = "http://localhost:8000"
    short_code_length: int = 7

    # Connection pool
    db_min_connections: int = 2
    db_max_connections: int = 10


settings = Settings()
