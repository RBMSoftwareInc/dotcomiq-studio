# app/db/logs_dao.py

from app.config.env_config import DB_URL
import psycopg2
import json


def get_click_logs_with_positions():
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()
    cur.execute("""
        SELECT query, results, clicked_position
        FROM search_logs
        WHERE clicked_position IS NOT NULL
        LIMIT 500
    """)
    rows = cur.fetchall()
    return [
        {
            "query": row[0],
            "results": json.loads(row[1]),
            "clicked_position": row[2]
        }
        for row in rows
    ]
