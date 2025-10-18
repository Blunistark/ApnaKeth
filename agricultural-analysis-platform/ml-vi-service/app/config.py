from pydantic import BaseSettings

class Settings(BaseSettings):
    # Database settings
    TEMPORAL_DB_HOST: str
    TEMPORAL_DB_PORT: int = 5432
    TEMPORAL_DB_NAME: str
    TEMPORAL_DB_USER: str
    TEMPORAL_DB_PASSWORD: str

    # RabbitMQ settings
    RABBITMQ_HOST: str
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str
    RABBITMQ_PASSWORD: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()