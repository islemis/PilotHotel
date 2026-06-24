"""
Configuration - Centralise tous les settings
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class Settings:
    """Application settings"""
    
    # API
    APP_NAME: str = "Hotel Review Intelligence API"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Groq
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    
    # Scraping
    DEFAULT_MAX_REVIEWS: int = int(os.getenv("DEFAULT_MAX_REVIEWS", "100"))
    REQUEST_TIMEOUT: int = 30
    REQUEST_DELAY: float = 1.5
    
    # Paths
    DATA_DIR: Path = BASE_DIR / "data"
    OUTPUT_DIR: Path = BASE_DIR / "output"
    
    @property
    def groq_available(self) -> bool:
        """Check if Groq is configured"""
        return bool(self.GROQ_API_KEY)

# Singleton instance
settings = Settings()