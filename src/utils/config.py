"""
Configuration settings for the AI Customer Service Agent.
"""

from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # App Configuration
    APP_NAME: str = "AI Customer Service Agent"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = ""
    MODEL_NAME: str = "gpt-3.5-turbo"
    TEMPERATURE: float = 0.7
    MAX_CONTEXT_LENGTH: int = 4000
    
    # Database Configuration
    VECTOR_DB_PATH: str = "./data/vector_db"
    CONVERSATION_DB_PATH: str = "./data/conversations.json"
    
    # Streamlit Configuration
    STREAMLIT_PORT: int = 8501
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()