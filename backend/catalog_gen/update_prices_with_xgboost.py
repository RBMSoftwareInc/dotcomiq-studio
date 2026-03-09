import logging
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from db.catalog_models import Product, SKU, Pricing
import xgboost as xgb
import pandas as pd

# Set up logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('price_update.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Database setup (replace with your connection string)
engine = create_engine('postgresql://rbmsoft@localhost:5432/ai_playground')
session = Session(engine)

# Load the XGBoost model
logger.info("Loading price model...")
price_model = xgb.Booster()
price_model.load_model("price_model.json")


# Function to predict price using XGBoost
def predict_price(category_name, popularity, dynamic_attributes):
    # Prepare data in the same format as training
    row = {
        "category_name": category_name,
        "popularity": popularity
    }
    for key, value in dynamic_attributes.items():
        row[f"attr_{key}"] = value
    df = pd.DataFrame([row])

    # Apply the same one-hot encoding as during training
    features = [col for col in df.columns]
    df = pd.get_dummies(df, columns=[col for col in df.columns if df[col].dtype == "object"])

    # Align columns with training data (add missing dummy columns)
    training_columns = price_model.feature_names
    for col in training_columns:
        if col not in df.columns:
            df[col] = 0
    df = df[training_columns]  # Ensure column order matches

    # Predict
    dmatrix = xgb.DMatrix(df)
    price = price_model.predict(dmatrix)[0]
    return max(5.0, round(float(price), 2))  # Ensure price is at least 5.0


# Update prices for Products
logger.info("Updating prices for Products...")
products = session.query(Product).all()
logger.info(f"Found {len(products)} products to process.")

for product in products:
    pricing = session.query(Pricing).filter(Pricing.product_id == product.id).first()
    if pricing:
        predicted_price = predict_price(product.category.name, product.popularity, product.dynamic_attributes)
        pricing.price = predicted_price
        logger.debug(f"Updated Pricing for Product: Product ID={product.id}, New Price={pricing.price}")
    else:
        logger.warning(f"No Pricing entry found for Product ID={product.id}")

# Update prices for SKUs
logger.info("Updating prices for SKUs...")
skus = session.query(SKU).all()
logger.info(f"Found {len(skus)} SKUs to process.")

for sku in skus:
    pricing = session.query(Pricing).filter(Pricing.sku_id == sku.id).first()
    if pricing:
        predicted_price = predict_price(sku.product.category.name, sku.product.popularity, sku.dynamic_attributes)
        pricing.price = predicted_price
        sku.price = predicted_price  # Update SKU price as well for consistency
        logger.debug(f"Updated Pricing for SKU: SKU ID={sku.id}, New Price={pricing.price}")
    else:
        logger.warning(f"No Pricing entry found for SKU ID={sku.id}")

# Commit to database
logger.info("Committing to database...")
session.commit()
logger.info("Database commit successful.")

session.close()
logger.info("Session closed. Price update complete.")