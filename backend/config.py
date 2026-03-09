"""
Backend config: load from environment (.env or env vars).
Required: DATABASE_URL (optional in dev).
Optional: SECRET_KEY, ENFORCE_CMS_AUTH (true/false), REDIS_URL.
"""
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "postgresql://rbmsoft@localhost:5432/ai_playground")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "static/uploads")
    CACHE_TYPE = os.getenv("CACHE_TYPE", "SimpleCache")
    CACHE_DEFAULT_TIMEOUT = int(os.getenv("CACHE_DEFAULT_TIMEOUT", "300"))
    REDIS_URL = os.getenv("REDIS_URL")  # If set, use RedisCache

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    # When True, CMS edit/publish enforce lock and role (requires X-User-Id / X-User-Role headers or session)
    ENFORCE_CMS_AUTH = os.getenv("ENFORCE_CMS_AUTH", "false").lower() in ("true", "1", "yes")
