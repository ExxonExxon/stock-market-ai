from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    """
    Application settings and environment variables.
    """
    
    # Local AI settings (for Ollama)
    local_ai_model_name: str = "llama3.1" # Default model
    local_ai_url: str = "http://localhost:11434/api/generate" # Default Ollama endpoint

    # Database connection string (default is local SQLite)
    database_url: str = "sqlite:///./stock_ai.db"
    
    # Environment mode (development, production, etc.)
    app_env: str = "development"
    
    # Logging level (INFO, DEBUG, ERROR, etc.)
    log_level: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

@lru_cache()
def get_settings():
    """
    Creates and caches a Settings instance.
    """
    return Settings()
