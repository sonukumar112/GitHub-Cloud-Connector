"""
Configuration management for GitHub Connector
Loads environment variables securely
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings loaded from environment variables"""
    
    # GitHub OAuth Settings
    GITHUB_CLIENT_ID: str = os.getenv("GITHUB_CLIENT_ID", "")
    GITHUB_CLIENT_SECRET: str = os.getenv("GITHUB_CLIENT_SECRET", "")
    GITHUB_REDIRECT_URI: str = os.getenv("GITHUB_REDIRECT_URI", "http://localhost:8000/auth/callback")
    
    # GitHub API Settings
    GITHUB_API_BASE: str = "https://api.github.com"
    GITHUB_AUTH_BASE: str = "https://github.com/login/oauth"
    
    # Application Settings
    APP_NAME: str = "GitHub Cloud Connector"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    @classmethod
    def validate(cls) -> None:
        """Validate critical configuration settings"""
        if not cls.GITHUB_CLIENT_ID or not cls.GITHUB_CLIENT_SECRET:
            raise ValueError(
                "Missing required environment variables: GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET"
            )


settings = Settings()
