from pydantic import BaseSettings

class Settings(BaseSettings):
    # RabbitMQ configuration
    RABBITMQ_HOST: str
    RABBITMQ_USER: str
    RABBITMQ_PASSWORD: str

    # Model paths
    HVSI_MODEL_PATH: str
    ENVI_MODEL_PATH: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()