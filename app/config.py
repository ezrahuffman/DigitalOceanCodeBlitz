from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str

    # App
    base_url: str = "http://localhost:8000"
    short_code_length: int = 7

    # Connection pool
    db_min_connections: int = 2
    db_max_connections: int = 10

    class Config:
        env_file = ".env"


settings = Settings()
