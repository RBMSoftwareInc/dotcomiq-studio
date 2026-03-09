from flask import Flask, request, jsonify, Blueprint
from flask_cors import CORS
import psycopg2
import json
import xgboost as xgb
from sentence_transformers import SentenceTransformer
from datetime import datetime

dynamic_price_bp = Blueprint('dynamic_price', __name__)
"""
conn = psycopg2.connect(
    dbname="ai_playground",
    user="rbmsoft",
    password="",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()
model = SentenceTransformer('all-MiniLM-L6-v2')
price_model = xgb.XGBRegressor()
price_model.load_model("train_pricing/price_model.json")
discount_model = xgb.XGBRegressor()
discount_model.load_model("train_pricing/discount_model.json")


@dynamic_price_bp.route('/dynamic_pricing', methods=['POST'])
def dynamic_pricing():
    data = request.get_json()
    prompt = data.get('prompt', '').lower()
    product_id = data.get('product_id')
    sku_id = data.get('sku_id')

    if not product_id and not sku_id:
        return jsonify({"error": "product_id or sku_id is required"}), 400

    # Fetch current data for prediction
    entity_id = sku_id if sku_id else product_id
    table = "skus" if sku_id else "products"
   
    row = cursor.fetchone()
    if not row:
        return jsonify({"error": "Entity not found"}), 404

    stock, popularity, dynamic_attrs = row
    dynamic_attrs = json.loads(dynamic_attrs) if dynamic_attrs else {}
    season = dynamic_attrs.get('season', 'All-Season')

    # Dynamic prompt processing
    demand_level = "medium"
    if "high demand" in prompt or "popular" in prompt:
        demand_level = "high"
    elif "low demand" in prompt or "unpopular" in prompt:
        demand_level = "low"

    # Prepare features
    features = [stock, popularity]
    for s in ['Summer', 'Winter', 'Fall', 'Spring']:
        features.append(1 if season == s else 0)
    features.append(1 if demand_level == "high" else 0)  # One-hot for demand
    features.append(0 if demand_level == "high" else 1 if demand_level == "low" else 0)

    # Predict price and discount
    predicted_price = max(5, price_model.predict([features])[0])  # Ensure minimum price
    predicted_discount = min(50, max(0, discount_model.predict([features])[0]))  # 0-50% discount

    # Apply update
    start_date = datetime.now().isoformat()
    
    conn.commit()

    return jsonify({
        "message": "Price updated dynamically",
        "product_id": product_id,
        "sku_id": sku_id,
        "new_price": predicted_price,
        "discount_percentage": predicted_discount,
        "prompt": prompt
    }), 200
"""