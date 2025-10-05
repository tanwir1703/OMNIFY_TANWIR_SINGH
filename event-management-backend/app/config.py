from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    database_url: str = "postgresql://tanwirsingh@localhost:5432/event_management"
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    timezone: str = "Asia/Kolkata"
    
    class Config:
        env_file = ".env"


settings = Settings()
