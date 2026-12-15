from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://fixmyuser:fixmypass@db:5432/fixmycampus"
    ML_SERVICE_URL: str = "http://ml-service:8001"
    # Comma separated list. Defaults cover the nginx frontend on :80, the Vite
    # dev server on :5173 and the 127.0.0.1 variants of both.
    CORS_ORIGINS: str = (
        "http://localhost,http://127.0.0.1,"
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:80"
    )

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()
