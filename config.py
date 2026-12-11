"""Application configuration loaded from environment variables."""

import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration for Smart Library AI Agent."""

    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-smart-library-secret-key-2026")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-smart-library-jwt-secret-2026")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=12)
    JWT_TOKEN_LOCATION = ["headers"]

    PORT = int(os.getenv("PORT", 5000))
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/smart_library_ai")

    # AI Provider Configuration
    AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini").lower()
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    # Library & Agent Rules
    DEFAULT_BORROW_DAYS = int(os.getenv("DEFAULT_BORROW_DAYS", 14))
    MAX_ACTIVE_BORROWS = int(os.getenv("MAX_ACTIVE_BORROWS", 5))
    AGENT_MAX_STEPS = int(os.getenv("AGENT_MAX_STEPS", 8))

    # Rate Limiting
    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")
