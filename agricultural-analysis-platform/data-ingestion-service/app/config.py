from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    TEMPORAL_DB_HOST: str = "localhost"
    TEMPORAL_DB_PORT: int = 5432
    TEMPORAL_DB_NAME: str = "temporal_data"
    TEMPORAL_DB_USER: str = "postgres"
    TEMPORAL_DB_PASSWORD: str = "postgres"

    SENTINEL_API_KEY: str = "demo_key"
    OPENWEATHER_API_KEY: str = "demo_key"
    FAO_API_KEY: str = "not_required"

    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()