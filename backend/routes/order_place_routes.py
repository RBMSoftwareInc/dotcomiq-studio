import json

from flask import Blueprint, request, jsonify
from sentence_transformers import SentenceTransformer
from transformers import pipeline  # For sentiment analysis
import psycopg2
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
import uuid
import spacy
from geopy.distance import geodesic

order_placement_bp = Blueprint('order_placement', __name__)

conn = psycopg2.connect(dbname="ai_playground", user="rbmsoft", password="", host="localhost",
                        port="5432")
cursor = conn.cursor()

nlp = spacy.load("en_core_web_sm")
model = SentenceTransformer('all-MiniLM-L6-v2')
sentiment_analyzer = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
eta_model = None
scaler = StandardScaler()


def train_eta_model():
    global eta_model, scaler
    cursor.execute("""
        SELECT o.shipping_method, o.origin_location, o.destination_location, 
               EXTRACT(EPOCH FROM (o.shipment_completed_at - o.shipment_initiated_at)) / 3600 AS delivery_hours
        FROM orders o
        WHERE o.shipment_completed_at IS NOT NULL AND o.order_status = 'Delivered'
    """)
    data = cursor.fetchall()
    if not data:
        return None

    df = pd.DataFrame(data, columns=['shipping_method', 'origin_location', 'destination_location', 'delivery_hours'])
    df = pd.get_dummies(df, columns=['shipping_method'], drop_first=True)
    df['distance_km'] = df.apply(
        lambda row: geodesic((row['origin_location'].split()[-1], 0), (row['destination_location'].split()[-1], 0)).km,
        axis=1)

    X = df[['distance_km'] + [col for col in df.columns if col.startswith('shipping_method_')]].values
    y = df['delivery_hours'].values

    if len(X) > 0 and len(y) > 0:
        X_scaled = scaler.fit_transform(X)
        eta_model = LGBMRegressor(n_estimators=100, learning_rate=0.1)
        eta_model.fit(X_scaled, y)
    return eta_model


eta_model = train_eta_model()


@order_placement_bp.route('/place_order', methods=['POST'])
def place_order():
    try:
        data = request.get_json()
        session_token = request.headers.get('X-Session-Token')
        query = data.get('query', '')

        # Validate session
        if not session_token or not cursor.execute(
                "SELECT 1 FROM sessions WHERE token = %s AND expires_at > CURRENT_TIMESTAMP",
                (session_token,)).fetchone():
            return jsonify({"error": "Invalid or expired session"}), 401

        # Mood-Aware Ordering (MAO): Analyze sentiment for urgency
        sentiment = sentiment_analyzer(query)[0]
        is_urgent = sentiment['label'] == 'POSITIVE' and 'urgent' in query.lower() or 'now' in query.lower()
        shipping_method = "Express" if is_urgent else "Standard"

        # Parse query with SpaCy
        doc = nlp(query)
        items = []
        for ent in doc.ents:
            if ent.label_ in ["PRODUCT", "QUANTITY", "SIZE"]:
                items.append((ent.text, ent.label_))
        requested_items = []
        current_item = {"product": None, "quantity": 1, "size": None}
        for text, label in items:
            if label == "PRODUCT":
                current_item["product"] = text
            elif label == "QUANTITY":
                current_item["quantity"] = int(text)
            elif label == "SIZE":
                current_item["size"] = text.lower()
                requested_items.append(current_item)
                current_item = {"product": None, "quantity": 1, "size": None}
        if current_item["product"]:
            requested_items.append(current_item)

        # Fetch matching SKUs with Proactive Substitution Intelligence (PSI)
        order_items = []
        subtotal = 0.0
        for item in requested_items:
            cursor.execute("""
                SELECT s.id, s.price, p.name, s.stock, s.attributes->>'size' AS size
                FROM skus s
                JOIN products p ON s.product_id = p.id
                WHERE LOWER(p.name) LIKE %s AND (s.attributes->>'size' = %s OR %s IS NULL)
                LIMIT 1
            """, (f"%{item['product'].lower()}%", item["size"], item["size"]))
            result = cursor.fetchone()

            if result and result[3] >= item["quantity"]:  # Check stock
                sku_id, price, product_name, stock, size = result
            else:
                # PSI: Find closest substitute
                cursor.execute("""
                    SELECT s.id, s.price, p.name, s.stock, s.attributes->>'size' AS size
                    FROM skus s
                    JOIN products p ON s.product_id = p.id
                    WHERE LOWER(p.name) LIKE %s AND s.stock >= %s
                    ORDER BY p.embedding <=> %s::vector
                    LIMIT 1
                """, (f"%{item['product'].lower()}%", item["quantity"], model.encode(item['product']).tolist()))
                substitute = cursor.fetchone()
                if substitute:
                    sku_id, price, product_name, stock, size = substitute
                    item["substituted"] = True
                    item["original_size"] = item["size"]
                    item["size"] = size
                else:
                    continue  # Skip if no substitute found

            item_subtotal = price * item["quantity"]
            order_items.append({
                "sku_id": sku_id,
                "product_name": product_name,
                "quantity": item["quantity"],
                "unit_price": price,
                "subtotal": item_subtotal,
                "item_discount": 0.0,
                "tax_amount": 0.0,
                "total_amount": item_subtotal,
                "substituted": item.get("substituted", False),
                "original_size": item.get("original_size"),
                "size": item["size"]
            })
            subtotal += item_subtotal

        if not order_items:
            return jsonify({"error": "No matching items found"}), 404

        # Calculate costs
        tax_amount = subtotal * 0.1
        shipping_cost = 5.0 if is_urgent else 10.0  # Lower cost for Express due to urgency
        total_amount = subtotal + tax_amount + shipping_cost

        # Create order
        order_number = f"ORD-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8]}"
        cursor.execute("""
            INSERT INTO orders (session_token, order_number, store_type, catalog_type, currency, subtotal, 
            shipping_cost,tax_amount, total_amount, order_status, payment_status, shipping_method, origin_location, 
             destination_location, billing_address, shipping_address)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (session_token, order_number, "Online", "Retail", "USD", subtotal, shipping_cost, tax_amount, total_amount,
              "Pending", "Pending", shipping_method, "Warehouse CA", "Customer NY",
              json.dumps({"street": "123 Main St"}), json.dumps({"street": "123 Main St"})))
        order_id = cursor.fetchone()[0]

        # Add order items
        for item in order_items:
            cursor.execute("""
                INSERT INTO order_items (order_id, sku_id, quantity, unit_price, subtotal, item_discount, tax_amount, total_amount, dynamic_attributes)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)
            """, (
            order_id, item["sku_id"], item["quantity"], item["unit_price"], item["subtotal"], item["item_discount"],
            item["tax_amount"], item["total_amount"],
            json.dumps({"substituted": item["substituted"], "original_size": item["original_size"]})))

        # Predict ETA
        features_df = pd.DataFrame({'shipping_method': [shipping_method], 'origin_location': ["Warehouse CA"],
                                    'destination_location': ["Customer NY"]})
        features_df = pd.get_dummies(features_df, columns=['shipping_method'], drop_first=True)
        distance_km = geodesic(("CA", 0), ("NY", 0)).km
        features_df['distance_km'] = distance_km
        features_df = features_df.reindex(columns=eta_model.feature_names_ if eta_model else ['distance_km'],
                                          fill_value=0)
        X = scaler.transform(features_df.values)

        eta_hours = eta_model.predict(X)[0] if eta_model else 24.0
        estimated_delivery = datetime.now() + timedelta(hours=eta_hours)

        cursor.execute(
            "UPDATE orders SET estimated_delivery_timestamp = %s, order_status = 'Processing', submitted_at = %s WHERE id = %s",
            (estimated_delivery, datetime.now(), order_id))

        # Log interaction
        query_id = str(uuid.uuid4())
        cursor.execute(
            "INSERT INTO interactions (query, action, session_token, details) VALUES (%s, %s, %s, %s::jsonb)",
            (query, "order_placed", session_token, json.dumps({'order_id': order_id, 'eta_hours': eta_hours}))
        )
        conn.commit()

        # Generate response with substitution info
        items_description = ", ".join([f"{item['quantity']} {item['product_name']}" + (
            f" (substituted from {item['original_size']} to {item['size']})" if item['substituted'] else "") for item in
                                       order_items])
        return jsonify({
            "message": f"Done! Order placed for {items_description}. ETA is {estimated_delivery.strftime('%Y-%m-%d %H:%M:%S')}.",
            "order_id": order_id,
            "order_number": order_number,
            "estimated_delivery_timestamp": estimated_delivery.isoformat()
        }), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500


@order_placement_bp.teardown_request
def teardown_request(exception):
    if exception:
        conn.rollback()
    cursor.close()
    conn.close()
