from flask import Blueprint, jsonify, request
from typing import List, Dict, Any

dashboard_router = Blueprint("dashboard_router", __name__, url_prefix="/api/v1")


@dashboard_router.route("/setup", methods=["POST"])
def setup():
    data = request.get_json()
    # Save setup data (e.g., to a database or config file)
    return jsonify({"status": "success"})


@dashboard_router.route("/search/logs", methods=["GET"])
def get_search_logs():
    logs = [
        {"keyword": "running shoes", "source": "web", "frequency": 150, "conversions": 10, "date": "2025-06-01"},
        {"keyword": "sneakers", "source": "mobile", "frequency": 200, "conversions": 15, "date": "2025-06-01"}
    ]
    return jsonify(logs)


@dashboard_router.route("/search/simulate", methods=["POST"])
def search_simulate():
    data = request.get_json()
    query = data.get("query", "")
    results = [
        {"title": f"Result 1 for {query}", "score": 0.95, "explanation": "High relevance due to keyword match",
         "metadata": {"category": "Shoes"}},
        {"title": f"Result 2 for {query}", "score": 0.85, "explanation": "Partial match with synonyms",
         "metadata": {"category": "Apparel"}}
    ]
    return jsonify({"results": results})


@dashboard_router.route("/settings/boost_bury", methods=["POST"])
def save_boost_bury():
    data = request.get_json()
    return jsonify({"status": "success"})


@dashboard_router.route("/settings/synonyms", methods=["POST"])
def save_synonyms():
    data = request.get_json()
    return jsonify({"status": "success"})


@dashboard_router.route("/settings/facets", methods=["POST"])
def save_facets():
    data = request.get_json()
    return jsonify({"status": "success"})


@dashboard_router.route("/settings/ranking_model", methods=["POST"])
def save_ranking_model():
    data = request.get_json()
    return jsonify({"status": "success"})


@dashboard_router.route("/settings/override", methods=["POST"])
def save_override():
    data = request.get_json()
    return jsonify({"status": "success"})
