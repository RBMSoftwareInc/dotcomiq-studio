from flask import Blueprint, request, jsonify
from datetime import datetime
from app.logger.event_dispatcher import (
    form_submitted,
    search_performed,
    product_clicked,
    cart_updated,
    emit_event
)

# Optional events you can enable
from blinker import signal
from user_agents import parse as parse_user_agent
import requests

login_event = signal("user_login")
wishlist_event = signal("wishlist_add")
page_view_event = signal("page_view")

logs_router = Blueprint('logs_router', __name__)


# --------- Logging Routes ---------

@logs_router.route("/search", methods=["POST"])
def log_search():
    data = request.get_json()
    payload = {
        "query": data.get("query"),
        "store_id": data.get("store_id"),
        "user_id": data.get("user_id"),
        "catalog": data.get("catalog"),
        "timestamp": datetime.utcnow().isoformat(),
        "client_id": data.get("client_id", "555")
    }
    emit_event(search_performed, payload)
    return jsonify({"status": "logged", "event": "search"})


@logs_router.route("/click", methods=["POST"])
def log_click():
    data = request.get_json()
    payload = {
        "product_id": data.get("product_id"),
        "sku_id": data.get("sku_id"),
        "user_id": data.get("user_id"),
        "timestamp": datetime.utcnow().isoformat(),
        "client_id": data.get("client_id", "555")
    }
    emit_event(product_clicked, payload)
    return jsonify({"status": "logged", "event": "product_click"})


@logs_router.route("/cart", methods=["POST"])
def log_cart():
    data = request.get_json()
    payload = {
        "user_id": data.get("user_id"),
        "sku_id": data.get("sku_id"),
        "action": data.get("action"),  # add/remove/update
        "quantity": data.get("quantity", 1),
        "timestamp": datetime.utcnow().isoformat(),
        "client_id": data.get("client_id", "555")
    }
    emit_event(cart_updated, payload)
    return jsonify({"status": "logged", "event": "cart_update"})


@logs_router.route("/form", methods=["POST"])
def log_form():
    data = request.get_json()
    payload = {
        "form_name": data.get("form_name"),
        "email": data.get("email"),
        "submitted_at": datetime.utcnow().isoformat(),
        "client_id": data.get("client_id", "555")
    }
    emit_event(form_submitted, payload)
    return jsonify({"status": "logged", "event": "form_submit"})


# --------- Optional Events ---------

@logs_router.route("/login", methods=["POST"])
def log_login():
    data = request.get_json()
    payload = {
        "user_id": data.get("user_id"),
        "timestamp": datetime.utcnow().isoformat(),
        "client_id": data.get("client_id", "555")
    }
    emit_event(login_event, payload)
    return jsonify({"status": "logged", "event": "user_login"})


@logs_router.route("/wishlist", methods=["POST"])
def log_wishlist():
    data = request.get_json()
    payload = {
        "user_id": data.get("user_id"),
        "product_id": data.get("product_id"),
        "action": data.get("action", "add"),  # add/remove
        "timestamp": datetime.utcnow().isoformat(),
        "client_id": data.get("client_id", "555")
    }
    emit_event(wishlist_event, payload)
    return jsonify({"status": "logged", "event": "wishlist_add"})


@logs_router.route("/pageview", methods=["POST"])
def log_page_view():
    data = request.get_json()
    payload = {
        "user_id": data.get("user_id"),
        "page_url": data.get("page_url"),
        "timestamp": datetime.utcnow().isoformat(),
        "client_id": data.get("client_id", "555")
    }
    emit_event(page_view_event, payload)
    return jsonify({"status": "logged", "event": "page_view"})


@logs_router.route("/log/metadata", methods=["POST"])
def log_metadata():
    user_agent_str = request.headers.get("User-Agent", "")
    ip_address = request.headers.get("X-Forwarded-For", request.remote_addr)

    # Parse user-agent
    ua = parse_user_agent(user_agent_str)
    device_info = {
        "is_mobile": ua.is_mobile,
        "is_tablet": ua.is_tablet,
        "is_pc": ua.is_pc,
        "browser": ua.browser.family,
        "os": ua.os.family,
        "device": ua.device.family
    }

    # Fetch IP geolocation
    location_data = {}
    try:
        geo_resp = requests.get(f"https://ipinfo.io/{ip_address}/json")
        if geo_resp.ok:
            geo_json = geo_resp.json()
            location_data = {
                "ip": ip_address,
                "city": geo_json.get("city"),
                "region": geo_json.get("region"),
                "country": geo_json.get("country"),
                "loc": geo_json.get("loc"),
                "org": geo_json.get("org")
            }
    except Exception as e:
        location_data = {"error": str(e)}

    return jsonify({
        "status": "captured",
        "ip_info": location_data,
        "device_info": device_info
    })
