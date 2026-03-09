"""
Health and readiness endpoints for orchestration (Docker, K8s).
GET /health — liveness (app running).
GET /ready — readiness (DB reachable).
"""
from flask import Blueprint, jsonify
from sqlalchemy import text
from extensions import db

health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health():
    """
    Liveness probe: app is running.
    ---
    tags:
      - Health
    responses:
      200:
        description: OK
    """
    return jsonify({"status": "ok", "service": "dotcomiq-backend"}), 200


@health_bp.route("/ready", methods=["GET"])
def ready():
    """
    Readiness probe: DB is reachable.
    ---
    tags:
      - Health
    responses:
      200:
        description: Ready
      503:
        description: Not ready (e.g. DB down)
    """
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ready", "database": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "not_ready", "error": str(e)}), 503
