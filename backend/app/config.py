from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "Smart-City Monitoring"
    APP_ENV: str = "development"
    ENVIRONMENT: str = "development"
    HOST: str = "0.0.0.0"
    PORT: int = 8001
    DATABASE_URL: str = "sqlite:///./smart_city.db"
    DATABASE_PATH: str = ""
    API_BASE_URL: str = ""
    STORAGE_MODE: str = "s3_primary"
    AWS_REGION: str = "ap-southeast-2"
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    SCHEDULER_ENABLED: bool = True
    AI_API_KEY: str = ""
    AI_MODEL: str = "openai/gpt-oss-20b"
    AI_BASE_URL: str = "https://api.groq.com/openai/v1"
    S3_ENDPOINT_URL: str = "http://127.0.0.1:4566"
    S3_BUCKET_NAME: str = "smart-city-monitoring"
    S3_ACCESS_KEY_ID: str = "test"
    S3_SECRET_ACCESS_KEY: str = "test"
    S3_REGION: str = "us-east-1"

    @property
    def effective_database_url(self) -> str:
        if self.DATABASE_PATH:
            return f"sqlite:///{self.DATABASE_PATH}"
        return self.DATABASE_URL

    @property
    def cors_origins(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
