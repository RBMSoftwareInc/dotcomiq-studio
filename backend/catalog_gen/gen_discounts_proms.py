import psycopg2
import random
import json
from datetime import datetime

conn = psycopg2.connect(
    dbname="ai_playground",
    user="rbmsoft",
    password="",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()

# Insert synthetic data into skus, products, and pricing
for i in range(1000):
    product_id = i // 10 + 1
    sku_id = i + 1
    cursor.execute(
        """
        INSERT INTO products (id, category_id, name, description, rating, popularity, dynamic_attributes)
        VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
        ON CONFLICT (id) DO NOTHING
        """,
        (product_id, 1, f"Product {i}", f"Description {i}", round(random.uniform(3.5, 5.0), 1), random.randint(10, 200), json.dumps({"season": random.choice(["Summer", "Winter", "Fall", "Spring"])}))
    )
    cursor.execute(
        """
        INSERT INTO skus (id, product_id, sku_code, dynamic_attributes)
        VALUES (%s, %s, %s, %s::jsonb)
        ON CONFLICT (id) DO NOTHING
        """,
        (sku_id, product_id, f"SKU-{i}", json.dumps({"size": random.choice(["S", "M", "L"])}))
    )
    cursor.execute(
        """
        INSERT INTO pricing (sku_id, price, start_date, discount_percentage, dynamic_attributes)
        VALUES (%s, %s, %s, %s, %s::jsonb)
        ON CONFLICT (sku_id, start_date) DO NOTHING
        """,
        (sku_id, round(random.uniform(10, 100), 2), datetime.now().isoformat(), round(random.uniform(0, 20), 2), json.dumps({"promo_code": f"CODE{i}"}))
    )

conn.commit()
cursor.close()
conn.close()