import os
import secrets

from dotenv import load_dotenv

load_dotenv()


class Settings:
    APP_ENV: str = os.getenv("APP_ENV", "development").strip().lower()
    IS_PRODUCTION: bool = APP_ENV == "production"

    # A process-local random key avoids a predictable development signing secret.
    # Production must provide a stable, unique secret through its environment.
    JWT_SECRET: str = os.getenv("JWT_SECRET", "").strip()
    if not JWT_SECRET and not IS_PRODUCTION:
        JWT_SECRET = secrets.token_urlsafe(48)
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "120"))

    # Admin access remains disabled until explicit credentials are configured.
    ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "").strip()
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "")

    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "complaints.db")
    DUPLICATE_THRESHOLD: float = float(os.getenv("DUPLICATE_THRESHOLD", "0.30"))

    # Optional external LLM settings
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "").strip()
    LLM_API_URL: str = os.getenv(
        "LLM_API_URL", "https://api.openai.com/v1/chat/completions"
    ).strip()
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini").strip()
    LLM_TIMEOUT_SECONDS: int = int(os.getenv("LLM_TIMEOUT_SECONDS", "8"))

    @classmethod
    def validate_production(cls) -> None:
        """Fail closed when production security settings are incomplete."""
        if not cls.IS_PRODUCTION:
            return
        if len(cls.JWT_SECRET) < 32:
            raise RuntimeError("Production requires JWT_SECRET with at least 32 characters.")
        if not cls.ADMIN_USERNAME or not cls.ADMIN_PASSWORD:
            raise RuntimeError("Production requires ADMIN_USERNAME and ADMIN_PASSWORD.")
        if len(cls.ADMIN_PASSWORD) < 12:
            raise RuntimeError("Production ADMIN_PASSWORD must be at least 12 characters.")


settings = Settings()
settings.validate_production()
