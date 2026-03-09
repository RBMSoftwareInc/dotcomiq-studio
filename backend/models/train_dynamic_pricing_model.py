import json
import pandas as pd
import xgboost as xgb
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import psycopg2

# Connect to database
conn = psycopg2.connect(
    dbname="ecommerce_playground",
    user="your_username",
    password="your_password",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()

# Fetch sample data (simulate historical pricing)
cursor.execute("""
    SELECT s.stock, p.popularity, p.dynamic_attributes->>'season' AS season, pr.price, pr.discount_percentage
    FROM skus s
    JOIN products p ON s.product_id = p.id
    JOIN pricing pr ON s.id = pr.sku_id
    WHERE pr.start_date <= CURRENT_TIMESTAMP
    AND (pr.end_date IS NULL OR pr.end_date > CURRENT_TIMESTAMP)
    LIMIT 1000
""")
data = cursor.fetchall()
columns = ["stock", "popularity", "season", "price", "discount_percentage"]
df = pd.DataFrame(data, columns=columns)

# Preprocess
df['season'] = df['season'].fillna('All-Season')
df = pd.get_dummies(df, columns=['season'], drop_first=True)
X = df.drop(['price', 'discount_percentage'], axis=1)
y_price = df['price']
y_discount = df['discount_percentage']

# Split data
X_train, X_test, y_price_train, y_price_test = train_test_split(X, y_price, test_size=0.2, random_state=42)
X_train_d, X_test_d, y_discount_train, y_discount_test = train_test_split(X, y_discount, test_size=0.2, random_state=42)

# Train price prediction model
price_model = xgb.XGBRegressor(objective='reg:squarederror', n_estimators=100, learning_rate=0.1)
price_model.fit(X_train, y_price_train)
price_pred = price_model.predict(X_test)
print(f"Price RMSE: {np.sqrt(mean_squared_error(y_price_test, price_pred))}")

# Train discount prediction model
discount_model = xgb.XGBRegressor(objective='reg:squarederror', n_estimators=100, learning_rate=0.1)
discount_model.fit(X_train_d, y_discount_train)
discount_pred = discount_model.predict(X_test_d)
print(f"Discount RMSE: {np.sqrt(mean_squared_error(y_discount_test, discount_pred))}")

# Save models
price_model.save_model("price_model.json")
discount_model.save_model("discount_model.json")

cursor.close()
conn.close()