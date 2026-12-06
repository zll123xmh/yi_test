from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    SECRET_KEY: str = "his-test-platform-fastapi-secret-key-2026-must-be-long-enough"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days
    SQLITE_DB_PATH: str = "./his_test_platform.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
