
import psycopg2


DB_URL = "postgresql://rbmsoft@localhost:5432/ai_playground"
STORE_ID = "store1"


def get_db():
    return psycopg2.connect(
        "postgresql://rbmsoft@localhost:5432/ai_playground"
    )
