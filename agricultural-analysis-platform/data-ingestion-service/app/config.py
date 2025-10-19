from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    TEMPORAL_DB_HOST: str = "localhost"
    TEMPORAL_DB_PORT: int = 5435
    TEMPORAL_DB_NAME: str = "temporal_data"
    TEMPORAL_DB_USER: str = "postgres"
    TEMPORAL_DB_PASSWORD: str = "temporal_pass_2024"

    USER_DB_HOST: str = "localhost"
    USER_DB_PORT: int = 5434
    USER_DB_NAME: str = "user_management"
    USER_DB_USER: str = "postgres"
    USER_DB_PASSWORD: str = "user_pass_2024"

    SENTINEL_API_KEY: str = "4887d1f2-f0f5-4bbc-9a4b-37f96fc806f7:WpjUbjTHGdUAPYodbNhZzbrXQ4qaYz6R"
    OPENWEATHER_API_KEY: str = "not_required"  # Using Open-Meteo (free, no key needed)
    FAO_API_KEY: str = "not_required"

    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str = "admin"
    RABBITMQ_PASSWORD: str = "rabbitmq_pass_2024"

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.TEMPORAL_DB_USER}:{self.TEMPORAL_DB_PASSWORD}@{self.TEMPORAL_DB_HOST}:{self.TEMPORAL_DB_PORT}/{self.TEMPORAL_DB_NAME}"

    @property
    def user_database_url(self) -> str:
        return f"postgresql+asyncpg://{self.USER_DB_USER}:{self.USER_DB_PASSWORD}@{self.USER_DB_HOST}:{self.USER_DB_PORT}/{self.USER_DB_NAME}"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()