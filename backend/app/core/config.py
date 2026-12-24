# backend/app/core/config.py
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "HR-Pulse API"
    DATABASE_URL: str
    # Azure sert seulement à `python main.py ingest`
    AZURE_LANGUAGE_ENDPOINT: str = ""
    AZURE_LANGUAGE_KEY: str = ""
    MODEL_PATH: str = "models/salary_model.pkl"
    RAW_DATA_PATH: str = "data/raw/jobs.csv"

    SECRET_KEY: str = Field(min_length=32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    # Sites autorisés à appeler l'API, séparés par des virgules
    CORS_ORIGINS: str = "http://localhost:4173,http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()