"""
Core configuration settings for the DocAI backend application.
Handles environment-specific configuration and AWS settings.
"""

from typing import Optional
from pydantic import BaseSettings, validator
import os


class Settings(BaseSettings):
    """Application settings with environment-based configuration."""
    
    # Application
    app_name: str = "DocAI Backend"
    debug: bool = False
    version: str = "1.0.0"
    
    # Database
    database_url: str = "postgresql://docai:password@localhost:5432/docai"
    database_echo: bool = False
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # AWS Configuration
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: str = "us-east-1"
    s3_bucket_name: str = "docai-documents"
    s3_upload_max_size: int = 50 * 1024 * 1024  # 50MB
    
    # Redis (for caching and sessions)
    redis_url: str = "redis://localhost:6379/0"
    
    # External APIs
    openai_api_key: Optional[str] = None
    
    # CORS
    allowed_origins: list = [
        "http://localhost:3000",
        "http://localhost:5173",
        "https://docai.app"
    ]
    
    # File Upload
    allowed_file_types: list = [
        "application/pdf",
        "application/vnd.ms-powerpoint",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    ]
    allowed_file_extensions: list = [".pdf", ".ppt", ".pptx"]
    
    @validator("database_url", pre=True)
    def validate_database_url(cls, v):
        """Validate database URL format."""
        if not v.startswith(("postgresql://", "postgresql+psycopg2://")):
            raise ValueError("Database URL must be a PostgreSQL connection string")
        return v
    
    @validator("secret_key", pre=True)
    def validate_secret_key(cls, v):
        """Ensure secret key is set and secure."""
        if not v or len(v) < 32:
            raise ValueError("Secret key must be at least 32 characters long")
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class DevelopmentSettings(Settings):
    """Development environment settings."""
    debug: bool = True
    database_echo: bool = True


class StagingSettings(Settings):
    """Staging environment settings."""
    debug: bool = False


class ProductionSettings(Settings):
    """Production environment settings."""
    debug: bool = False
    
    @validator("secret_key", pre=True)
    def validate_production_secret_key(cls, v):
        """Ensure production secret key is properly set."""
        if v == "your-secret-key-change-in-production":
            raise ValueError("Must set a secure secret key in production")
        return v


def get_settings() -> Settings:
    """Get settings based on environment."""
    environment = os.getenv("ENVIRONMENT", "development").lower()
    
    if environment == "production":
        return ProductionSettings()
    elif environment == "staging":
        return StagingSettings()
    else:
        return DevelopmentSettings()


# Global settings instance
settings = get_settings()