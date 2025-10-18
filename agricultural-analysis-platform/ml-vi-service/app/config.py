from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database settings
    TEMPORAL_DB_HOST: str = "localhost"
    TEMPORAL_DB_PORT: int = 5432
    TEMPORAL_DB_NAME: str = "temporal_data"
    TEMPORAL_DB_USER: str = "postgres"
    TEMPORAL_DB_PASSWORD: str = "postgres"

    # RabbitMQ settings
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str = "guest"
    RABBITMQ_PASSWORD: str = "guest"

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.TEMPORAL_DB_USER}:{self.TEMPORAL_DB_PASSWORD}@{self.TEMPORAL_DB_HOST}:{self.TEMPORAL_DB_PORT}/{self.TEMPORAL_DB_NAME}"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()