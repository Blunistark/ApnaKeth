from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database configuration
    USER_DB_HOST: str = "localhost"
    USER_DB_PORT: int = 5434
    USER_DB_NAME: str = "user_management"
    USER_DB_USER: str = "postgres"
    USER_DB_PASSWORD: str = "postgres"

    # RabbitMQ configuration
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str = "guest"
    RABBITMQ_PASSWORD: str = "guest"

    # API Keys
    FAO_API_KEY: str = "not_required"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()