from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI PDF Chat (Local)"
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Database
    CHROMA_DB_PATH: str = "./chroma_db"
    MONGODB_URL: str = "mongodb://127.0.0.1:27017/pdfcaht"
    
    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_LLM_MODEL: str = "mistral"
    OLLAMA_EMBED_MODEL: str = "nomic-embed-text"
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
