from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    APP_NAME: str = "AI Collaboration Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # API Keys
    OPENROUTER_API_KEY: str
    LANGSMITH_API_KEY: Optional[str] = None
    
    # LangSmith Configuration
    LANGSMITH_PROJECT: str = "ai-collaboration-platform"
    LANGSMITH_TRACING: bool = True
    
    # Database
    DATABASE_URL: str = "sqlite:///./database/ai_collaboration.db"
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Agent Configuration
    DEFAULT_MODEL: str = "openai/gpt-3.5-turbo"
    MAX_ITERATIONS: int = 3
    QUALITY_THRESHOLD: float = 7.0
    MAX_TOKENS: int = 4000
    
    # Cost Tracking
    TRACK_COSTS: bool = True
    COST_CURRENCY: str = "USD"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()


def get_database_url() -> str:
    """Get the database URL with proper path resolution."""
    if settings.DATABASE_URL.startswith("sqlite:///"):
        # Convert relative path to absolute
        db_path = settings.DATABASE_URL.replace("sqlite:///", "")
        if not os.path.isabs(db_path):
            # Make it relative to the backend directory
            backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(backend_dir, db_path)
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
        return f"sqlite:///{db_path}"
    return settings.DATABASE_URL