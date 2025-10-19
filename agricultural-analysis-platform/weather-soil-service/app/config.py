from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Temporal Database (for raw sensor data)
    TEMPORAL_DB_HOST: str = "localhost"
    TEMPORAL_DB_PORT: int = 5435
    TEMPORAL_DB_NAME: str = "temporal_data"
    TEMPORAL_DB_USER: str = "postgres"
    TEMPORAL_DB_PASSWORD: str = "temporal_pass_2024"

    # Analyzed Database (for ML results)
    ANALYZED_DB_HOST: str = "localhost"
    ANALYZED_DB_PORT: int = 5433
    ANALYZED_DB_NAME: str = "analyzed_results"
    ANALYZED_DB_USER: str = "postgres"
    ANALYZED_DB_PASSWORD: str = "analyzed_pass_2024"

    # User Database (for land parcel information)
    USER_DB_HOST: str = "localhost"
    USER_DB_PORT: int = 5434
    USER_DB_NAME: str = "user_management"
    USER_DB_USER: str = "postgres"
    USER_DB_PASSWORD: str = "user_pass_2024"

    # RabbitMQ configuration
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str = "admin"
    RABBITMQ_PASSWORD: str = "rabbitmq_pass_2024"

    # API Keys
    FAO_API_KEY: str = "not_required"

    @property
    def temporal_database_url(self) -> str:
        return f"postgresql+asyncpg://{self.TEMPORAL_DB_USER}:{self.TEMPORAL_DB_PASSWORD}@{self.TEMPORAL_DB_HOST}:{self.TEMPORAL_DB_PORT}/{self.TEMPORAL_DB_NAME}"

    @property
    def analyzed_database_url(self) -> str:
        return f"postgresql+asyncpg://{self.ANALYZED_DB_USER}:{self.ANALYZED_DB_PASSWORD}@{self.ANALYZED_DB_HOST}:{self.ANALYZED_DB_PORT}/{self.ANALYZED_DB_NAME}"

    @property
    def user_database_url(self) -> str:
        return f"postgresql+asyncpg://{self.USER_DB_USER}:{self.USER_DB_PASSWORD}@{self.USER_DB_HOST}:{self.USER_DB_PORT}/{self.USER_DB_NAME}"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()