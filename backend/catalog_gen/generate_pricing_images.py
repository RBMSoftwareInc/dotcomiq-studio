import random
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from db.catalog_models import Product, SKU, Pricing, Image  # Adjust import based on your file structure
import logging

# Set up logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pricing_images_generation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Database setup (replace with your connection string)
engine = create_engine('postgresql://rbmsoft@localhost:5432/ai_playground')
session = Session(engine)

base_url = "https://rbmsoft.ai/"

# Generate Pricing and Images for existing Products and SKUs
logger.info("Starting pricing and images generation...")

# Fetch all products
with session.no_autoflush:  # Prevent autoflush during query
    products = session.query(Product).all()
logger.info(f"Found {len(products)} products to process.")

for product in products:
    # Generate Pricing for Product
    pricing = Pricing(
        product=product,  # Assign relationship object
        price=round(random.uniform(5, 2000), 2),
        start_date=datetime.now(),
        discount_percentage=0.0,
        dynamic_attributes={"base_price": "true"}
    )
    session.add(pricing)
    logger.debug(f"Created Pricing for Product: Product ID={product.id}, Price={pricing.price}")

    # Generate Image for Product
    image = Image(
        product=product,  # Assign relationship object
        url=f"{base_url}{product.id}.jpg",
        alt_text=f"{product.name} Image",
        is_primary=True,
        dynamic_attributes={}
    )
    session.add(image)
    logger.debug(f"Created Image for Product: Product ID={product.id}, URL={image.url}")

# Fetch all SKUs
with session.no_autoflush:  # Prevent autoflush during query
    skus = session.query(SKU).all()
logger.info(f"Found {len(skus)} SKUs to process.")

for sku in skus:
    # Generate Pricing for SKU
    pricing = Pricing(
        sku=sku,  # Assign relationship object
        price=sku.price,  # Use the price already set in SKU
        start_date=datetime.now(),
        discount_percentage=random.uniform(0, 30),
        dynamic_attributes={"promo_code": f"PROMO{random.randint(10, 99)}"}
    )
    session.add(pricing)
    logger.debug(f"Created Pricing for SKU: SKU ID={sku.id}, Price={pricing.price}, Discount={pricing.discount_percentage}")

    # Generate Image for SKU
    image = Image(
        sku=sku,  # Assign relationship object
        url=f"{base_url}{sku.id}.jpg",
        alt_text=f"{sku.sku_code} Image",
        is_primary=True,
        dynamic_attributes={"angle": random.choice(["front", "side", "back"])}
    )
    session.add(image)
    logger.debug(f"Created Image for SKU: SKU ID={sku.id}, URL={image.url}")

# Commit to database
logger.info("Committing to database...")
session.commit()
logger.info("Database commit successful.")

session.close()
logger.info("Session closed. Pricing and images generation complete.")