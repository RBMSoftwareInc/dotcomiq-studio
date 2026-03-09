import json

from flask import Blueprint, request, jsonify
from app import get_db
import datetime

console_setup_bp = Blueprint('console_setup_bp', __name__)


@console_setup_bp.route("/setup", methods=["POST"])
def save_setup_config():
    data = request.json
    db = get_db()
    cur = db.cursor()

    store_id = data.get("store_id")
    store_profile = data.get("store_profile", {})
    business_name = store_profile.get("business_name")
    domain = store_profile.get("domain")
    industry = store_profile.get("industry")
    locale = store_profile.get("locale", [])
    store_type = store_profile.get("store_type")

    if not store_id or not business_name:
        return jsonify({"error": "Missing store_id or business name"}), 400

    cur.execute("""
        INSERT INTO searchiq.console_setup_config 
        (store_id, business_name, domain, industry, locale, store_type, config, created_at, updated_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, NOW(), NOW())
        ON CONFLICT (store_id) DO UPDATE
        SET config = EXCLUDED.config,
            updated_at = NOW()
    """, (
        store_id,
        business_name,
        domain,
        industry,
        locale,
        store_type,
        json.dumps(data)
    ))

    db.commit()
    return jsonify({"success": True})


@console_setup_bp.route("/setup/<domain>", methods=["GET"])
def get_setup_config(store_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT config FROM searchiq.console_setup_config WHERE store_id = %s", (store_id,))
    row = cur.fetchone()
    if row:
        return jsonify(row[0])
    return jsonify({"error": "Config not found"}), 404