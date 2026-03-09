import json
import redis
import requests
from blinker import signal
from datetime import datetime

# --- Redis Setup ---
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# --- Google Analytics Setup (GA4) ---
GA_MEASUREMENT_ID = "G-XXXXXXXXXX"  # Replace with your GA4 ID
GA_API_SECRET = "your_api_secret_here"  # Replace with GA API secret
GA_ENDPOINT = f"https://www.google-analytics.com/mp/collect?measurement_id={GA_MEASUREMENT_ID}&api_secret={GA_API_SECRET}"

# --- Signals ---
form_submitted = signal("form_submitted")
search_performed = signal("search_performed")
product_clicked = signal("product_clicked")
cart_updated = signal("cart_updated")


# --- Helper: Post to Google Analytics ---
def post_to_ga(event_name, payload):
    if not GA_MEASUREMENT_ID or not GA_API_SECRET:
        return

    try:
        data = {
            "client_id": payload.get("client_id", "555"),
            "events": [
                {
                    "name": event_name,
                    "params": payload
                }
            ]
        }
        headers = {"Content-Type": "application/json"}
        response = requests.post(GA_ENDPOINT, data=json.dumps(data), headers=headers)
        print(f"GA POST: {event_name} => Status {response.status_code}")
    except Exception as e:
        print(f"[GA Error] {e}")


# --- Signal Handlers ---

@form_submitted.connect
def handle_form_submitted(sender, data):
    redis_client.publish("form_submitted", json.dumps(data))
    post_to_ga("form_submit", data)


@search_performed.connect
def handle_search(sender, data):
    redis_client.publish("search_performed", json.dumps(data))
    post_to_ga("search", data)


@product_clicked.connect
def handle_click(sender, data):
    redis_client.publish("product_clicked", json.dumps(data))
    post_to_ga("product_click", data)


@cart_updated.connect
def handle_cart(sender, data):
    redis_client.publish("cart_updated", json.dumps(data))
    post_to_ga("cart_update", data)


# --- Utility to manually emit event ---
def emit_event(signal, payload):
    signal.send("SearchIQ", data=payload)
