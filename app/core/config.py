from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
from urllib.parse import quote_plus

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

    app_name: str = "Finance Tracker"
    app_env: str = "development"
    debug: bool = True

    postgres_user: str
    postgres_password: str
    postgres_db: str
    # 🔥 ВАЖНО: Используем 127.0.0.1 вместо localhost по умолчанию
    postgres_host: str = "127.0.0.1" 
    postgres_port: int = 5432
    database_url: str = ""

    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    cors_origins: List[str] = ["http://localhost:8000"]

    def get_database_url(self) -> str:
        if self.database_url:
            return self.database_url
        user = quote_plus(self.postgres_user)
        password = quote_plus(self.postgres_password)
        # 🔥 Явно указываем хост из настроек (127.0.0.1)
        return (
            f"postgresql+asyncpg://{user}:{password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )
    
    def get_sync_database_url(self, driver: str = "psycopg") -> str:
        if self.database_url:
             base = self.database_url.replace("postgresql+asyncpg", "postgresql")
             return base.replace("postgresql://", f"postgresql+{driver}://")
        
        user = quote_plus(self.postgres_user)
        password = quote_plus(self.postgres_password)
        return (
            f"postgresql+{driver}://{user}:{password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

settings = Settings()