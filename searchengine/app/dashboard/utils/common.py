import requests

from typing import Optional, Dict, Any

# Flask API base URL
API_BASE_URL = "http://localhost:5001"


# Helper function to call Flask API
def call_api(endpoint: str, method: str = "GET", data: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    try:
        url = f"{API_BASE_URL}/{endpoint}"
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"API Error: {str(e)}")
        return None
