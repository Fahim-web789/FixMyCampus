"""Application settings, read from environment variables (see .env.example)."""
import os


class Settings:
    # Database connection string. In Docker Compose this points to the db service.
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "postgresql://postgres:postgres@db:5432/ticketdb"
    )
    # Base URL of the ML service (used by routers/ml.py).
    ML_SERVICE_URL: str = os.getenv("ML_SERVICE_URL", "http://ml:8001")
    # Comma-separated list of frontend origins allowed by CORS.
    CORS_ORIGINS: list[str] = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
        if o.strip()
    ]


settings = Settings()
