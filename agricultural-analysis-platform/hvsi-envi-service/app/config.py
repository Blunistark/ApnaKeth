from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # RabbitMQ configuration
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_USER: str = "guest"
    RABBITMQ_PASSWORD: str = "guest"

    # Model paths
    HVSI_MODEL_PATH: str = "trained_models/hvsi_model.h5"
    ENVI_MODEL_PATH: str = "trained_models/envi_model.pth"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()