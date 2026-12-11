import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    JWT_SECRET: str = os.getenv("JWT_SECRET", "dev-fallback-secret-change-in-prod")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "120"))

    ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "admin123")

    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "complaints.db")
    DUPLICATE_THRESHOLD: float = float(os.getenv("DUPLICATE_THRESHOLD", "0.30"))

    # Optional external LLM settings
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "").strip()
    LLM_API_URL: str = os.getenv(
        "LLM_API_URL", "https://api.openai.com/v1/chat/completions"
    ).strip()
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini").strip()
    LLM_TIMEOUT_SECONDS: int = int(os.getenv("LLM_TIMEOUT_SECONDS", "8"))


settings = Settings()
