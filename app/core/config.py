import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-prod")
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    # Database mode: 'local' or 'production'
    DATABASE_MODE = os.getenv("DATABASE_MODE", "local")

    # Local SQLite database
    SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "resumes.db")

    # Supabase (production only)
    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

    # Gemini
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

    # Upload settings
    MAX_FILE_SIZE_MB = 10
    ALLOWED_EXTENSIONS = {"pdf", "docx"}

    @classmethod
    def validate(cls):
        """Check that required config values are set."""
        missing = []

        if cls.DATABASE_MODE == "production":
            if not cls.SUPABASE_URL:
                missing.append("SUPABASE_URL")
            if not cls.SUPABASE_KEY:
                missing.append("SUPABASE_KEY")

        if not cls.GEMINI_API_KEY:
            missing.append("GEMINI_API_KEY")

        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
