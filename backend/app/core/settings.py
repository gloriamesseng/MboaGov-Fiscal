import os

class Settings:
    OLLAMA_BASE_URL: str = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    )
    OLLAMA_MODEL = "llama3.2:1b-instruct-q4_K_M"
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    DATABASE_URL = "postgresql+asyncpg://postgres:postgres@db:5432/app"
    PROJECT_NAME = os.getenv("PROJECT_NAME", "MboaGov_Fiscal")

settings = Settings()
