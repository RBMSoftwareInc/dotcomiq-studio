from flask_sqlalchemy import SQLAlchemy
from flask_caching import Cache
import psycopg2
from sqlalchemy.dialects.postgresql import JSONB

db = SQLAlchemy()
cache = Cache()


def get_db():
    return psycopg2.connect(
        "postgresql://rbmsoft@localhost:5432/ai_playground"
    )
