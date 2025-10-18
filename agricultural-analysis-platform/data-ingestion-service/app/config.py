from pydantic import BaseSettings

class Settings(BaseSettings):
    TEMPORAL_DB_HOST: str
    TEMPORAL_DB_PORT: int = 5432
    TEMPORAL_DB_NAME: str
    TEMPORAL_DB_USER: str
    TEMPORAL_DB_PASSWORD: str

    SENTINEL_API_KEY: str
    OPENWEATHER_API_KEY: str
    FAO_API_KEY: str

    RABBITMQ_HOST: str
    RABBITMQ_PORT: int = 5672

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()