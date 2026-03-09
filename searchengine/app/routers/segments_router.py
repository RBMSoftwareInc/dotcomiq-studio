# File: app/routes/segments_router.py

from flask import Blueprint, request, jsonify
import psycopg2
from app.config.env_config import DB_URL

segment_router = Blueprint('segments_router', __name__)


@segment_router.route("/assign-segment", methods=["POST"])
def assign_segment():
    data = request.get_json()
    user_id = data.get("user_id")
    segment_name = data.get("segment")

    if not user_id or not segment_name:
        return jsonify({"error": "user_id and segment are required"}), 400

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    cur.execute("SELECT id FROM searchiq_segments.user_segments WHERE segment_name = %s", (segment_name,))
    seg_row = cur.fetchone()
    if not seg_row:
        return jsonify({"error": "Invalid segment"}), 400

    segment_id = seg_row[0]
    cur.execute("""
        INSERT INTO searchiq_segments.user_segment_map(user_id, segment_id)
        VALUES (%s, %s)
        ON CONFLICT DO NOTHING
    """, (user_id, segment_id))
    conn.commit()
    cur.close()
    conn.close()

    return jsonify({"status": "assigned"})


@segment_router.route("/user-segments", methods=["GET"])
def get_user_segments():
    user_id = request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "user_id is required"}), 400

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()
    cur.execute("""
        SELECT s.segment_name FROM searchiq_segments.user_segments s
        JOIN searchiq_segments.user_segment_map m ON s.id = m.segment_id
        WHERE m.user_id = %s
    """, (user_id,))
    segments = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()

    return jsonify({"user_id": user_id, "segments": segments})
