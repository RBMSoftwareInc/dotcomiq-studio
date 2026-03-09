# /app/routes/setup_config.py
import json
import uuid
from datetime import datetime, timedelta

from flask import Blueprint, request, jsonify
from extensions import db, get_db, psycopg2
from db.db_models import UserConfig

setup_bp = Blueprint('setup', __name__)


@setup_bp.route('/save', methods=['POST'])
def save_user_config():
    data = request.json

    if not data.get('email') or not data.get('name'):
        return jsonify({"error": "Name and email are required"}), 400

    try:
        config = UserConfig(
            name=data.get('name'),
            email=data.get('email'),
            company=data.get('company'),
            company_size=data.get('company_size'),
            purpose=data.get('purpose'),
            store_type=data.get('store_type'),
            country=data.get('country'),
            currency=data.get('currency'),
            timezone=data.get('timezone'),
            delivery_profile=data.get('delivery_profile'),
            product_size_behavior=data.get('product_size_behavior'),
            ai_focus_areas=data.get('ai_focus_areas', [])
        )
        db.session.add(config)
        db.session.commit()
        return jsonify({'message': 'Configuration saved successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@setup_bp.route('/userinfo', methods=['GET'])
def get_user_info():
    conn = get_db()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    cur.execute("SELECT * FROM user_configs ORDER BY created_at DESC LIMIT 1")
    user = cur.fetchone()

    if not user:
        return jsonify({'error': 'No user data found'}), 404

    return jsonify(dict(user))


# -------------------------
# 1. Create Session
# -------------------------
@setup_bp.route('/create-session', methods=['POST'])
def create_session():
    data = request.json
    token = str(uuid.uuid4())
    expires_at = datetime.utcnow() + timedelta(days=1)

    query = """
        INSERT INTO sessions (token, user_info, store_type, country, currency, created_at, expires_at)
        VALUES (%s, %s, %s, %s, %s, NOW(), %s)
    """
    values = (
        token,
        json.dumps(data.get('user_info', {})),
        data.get('store_type'),
        data.get('country'),
        data.get('currency'),
        expires_at,
    )

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(query, values)
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"status": "success", "token": token}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# -------------------------
# 2. Get Session by Token
# -------------------------
@setup_bp.route('/get-session', methods=['GET'])
def get_session():
    token = request.args.get('token')
    if not token:
        return jsonify({"status": "error", "message": "token is required"}), 400

    query = "SELECT token, user_info, store_type, country, currency, created_at, expires_at FROM sessions WHERE token = %s"

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(query, (token,))
        row = cur.fetchone()
        cur.close()
        conn.close()

        if not row:
            return jsonify({"status": "error", "message": "Session not found"}), 404

        return jsonify({
            "token": row[0],
            "user_info": row[1],
            "store_type": row[2],
            "country": row[3],
            "currency": row[4],
            "created_at": row[5],
            "expires_at": row[6]
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# -------------------------
# 3. Log Interaction (Generic JSON)
# -------------------------
@setup_bp.route('/api/log-interaction', methods=['POST'])
def log_interaction():
    data = request.json
    query = """
        INSERT INTO interactions (query, action, sku_id, product_id, session_token, details)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    values = (
        data.get("query"),
        data.get("action"),
        data.get("sku_id"),
        data.get("product_id"),
        data.get("session_token"),
        json.dumps(data.get("details", {}))
    )

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(query, values)
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"status": "success"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# -------------------------
# 4. Get All Interactions by Session
# -------------------------
@setup_bp.route('/api/session-interactions', methods=['GET'])
def get_interactions_by_session():
    token = request.args.get('session_token')
    if not token:
        return jsonify({"status": "error", "message": "session_token is required"}), 400

    query = """
        SELECT id, query, action, sku_id, product_id, details, timestamp 
        FROM interactions 
        WHERE session_token = %s 
        ORDER BY timestamp DESC
    """

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(query, (token,))
        rows = cur.fetchall()
        cur.close()
        conn.close()

        interactions = [{
            "id": row[0],
            "query": row[1],
            "action": row[2],
            "sku_id": row[3],
            "product_id": row[4],
            "details": row[5],
            "timestamp": row[6]
        } for row in rows]

        return jsonify(interactions), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500