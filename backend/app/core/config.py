"""
Controllership Central - Core Configuration
Loads settings from environment variables
"""
from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Controllership Central"
    APP_VERSION: str = "2.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = True
    
    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 40
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: str | None = None
    REDIS_TTL: int = 3600
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
    CELERY_TASK_TRACK_STARTED: bool = True
    CELERY_TASK_TIME_LIMIT: int = 1800
    CELERY_TASK_SOFT_TIME_LIMIT: int = 1500
    
    # JWT Authentication
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_HOURS: int = 8
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Azure AD
    AZURE_AD_ENABLED: bool = False
    AZURE_AD_TENANT_ID: str | None = None
    AZURE_AD_CLIENT_ID: str | None = None
    AZURE_AD_CLIENT_SECRET: str | None = None
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
    ]
    
    # Email
    SMTP_HOST: str = "smtp.office365.com"
    SMTP_PORT: int = 587
    SMTP_USER: str
    SMTP_PASSWORD: str
    SMTP_FROM: str
    SMTP_TLS: bool = True
    
    # Azure Storage
    AZURE_STORAGE_ENABLED: bool = False
    AZURE_STORAGE_CONNECTION_STRING: str | None = None
    AZURE_STORAGE_CONTAINER_NAME: str = "uploads"
    
    # Application Insights
    APPINSIGHTS_ENABLED: bool = False
    APPINSIGHTS_INSTRUMENTATION_KEY: str | None = None
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    LOG_FORMAT: str = "json"
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 50
    MAX_PAGE_SIZE: int = 1000
    
    # File Uploads
    MAX_UPLOAD_SIZE_MB: int = 50
    ALLOWED_UPLOAD_EXTENSIONS: List[str] = [".xlsx", ".xls", ".csv", ".pdf", ".docx"]
    
    # Background Jobs
    SYNC_JOB_INTERVAL_MINUTES: int = 5
    CLEANUP_JOB_INTERVAL_DAYS: int = 1
    NOTIFICATION_JOB_INTERVAL_HOURS: int = 1
    
    # Super Users
    SUPER_USERS: str = ""
    
    @property
    def super_user_list(self) -> List[str]:
        """Parse comma-separated super users"""
        return [email.strip() for email in self.SUPER_USERS.split(",") if email.strip()]
    
    @property
    def ACCESS_TOKEN_EXPIRE_HOURS(self) -> int:
        """Alias for JWT_ACCESS_TOKEN_EXPIRE_HOURS"""
        return self.JWT_ACCESS_TOKEN_EXPIRE_HOURS
    
    @property
    def REFRESH_TOKEN_EXPIRE_DAYS(self) -> int:
        """Alias for JWT_REFRESH_TOKEN_EXPIRE_DAYS"""
        return self.JWT_REFRESH_TOKEN_EXPIRE_DAYS
    
    # Performance
    ENABLE_QUERY_LOGGING: bool = False
    SLOW_QUERY_THRESHOLD_MS: int = 1000
    ENABLE_CACHING: bool = True
    CACHE_PREFIX: str = "cc:"
    
    # Security
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1"]
    SECURE_COOKIES: bool = False
    SESSION_COOKIE_NAME: str = "cc_session"
    CSRF_ENABLED: bool = True
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings instance
    Returns the same instance on subsequent calls
    """
    return Settings()


# Global settings instance
settings = get_settings()
