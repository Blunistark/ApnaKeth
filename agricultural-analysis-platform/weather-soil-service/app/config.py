from pydantic import BaseSettings

class Settings(BaseSettings):
    # Database configuration
    USER_DB_HOST: str
    USER_DB_PORT: int
    USER_DB_NAME: str
    USER_DB_USER: str
    USER_DB_PASSWORD: str

    # RabbitMQ configuration
    RABBITMQ_HOST: str
    RABBITMQ_PORT: int
    RABBITMQ_USER: str
    RABBITMQ_PASSWORD: str

    # API Keys
    FAO_API_KEY: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()