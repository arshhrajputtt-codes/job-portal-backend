from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Core
    app_name: str = "Job Portal Backend"
    environment: str = "development"

    # Database
    database_url: str = "sqlite:///./jobportal.db"

    # JWT
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24

    # Redis / Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"

    # Google OAuth
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/auth/google/callback"

    # Uploads
    upload_dir: str = "uploads"
    max_resume_size_mb: int = 5

    # Email (stubbed — swap for real SMTP/SendGrid creds in production)
    email_from: str = "noreply@jobportal.example.com"

    class Config:
        env_file = ".env"


settings = Settings()
