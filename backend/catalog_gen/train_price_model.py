import random
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from extensions import db
from db.catalog_models import Product, SKU, Category, Catalog, Pricing, Image
import logging
import xgboost as xgb
import numpy as np
import pandas as pd

# Set up logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('price_model_training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Database setup (replace with your connection string)
engine = create_engine('postgresql://rbmsoft@localhost:5432/ai_playground')
session = Session(engine)

# Bind Flask-SQLAlchemy to the engine and recreate tables
db.Model.metadata.bind = engine
#logger.info("Dropping existing tables...")
#db.drop_all()
logger.info("Creating tables from models...")
#db.create_all()

# Centralized attribute definitions for all store types
store_types = {
    "Fashion & Apparel": {
        "categories": ["Men’s Clothing", "Women’s Clothing", "Kids’ Clothing", "Sportswear", "Lingerie", "Casual Wear",
                       "Formal Wear", "Outerwear", "Ethnic Wear", "Accessories"],
        "attributes": {
            "size": ["XS", "S", "M", "L", "XL", "XXL", "2T", "4T", "6", "8", "10", "12", "14", "16"],
            "color": ["Red", "Blue", "Black", "Green", "White", "Gray", "Pink"],
            "gender": ["Men", "Women", "Kids", "Unisex"],
            "age_group": ["Infant", "Toddler", "Child", "Teen", "Adult"],
            "season": ["Summer", "Winter", "Fall", "Spring", "All-Season"],
            "type": ["Casual", "Sportswear", "Innerwear", "Lingerie", "Formal", "Active", "Outer", "Ethnic"]
        }
    },
    "Electronics & Gadgets": {
        "categories": ["Smartphones", "Laptops", "Audio Equipment", "Cameras", "Gaming Consoles", "Wearables",
                       "Accessories", "Smart Home Devices", "Power Banks", "Drones"],
        "attributes": {
            "brand": ["Samsung", "Apple", "Sony", "Dell", "HP"],
            "storage": ["32GB", "64GB", "128GB", "256GB", "512GB"],
            "color": ["Black", "Silver", "Gold", "White"],
            "warranty": ["1 Year", "2 Years", "No Warranty"]
        }
    },
    "Grocery & Essentials": {
        "categories": ["Fresh Produce", "Dairy", "Bakery", "Beverages", "Canned Goods", "Cleaning Supplies",
                       "Personal Care", "Baby Products", "Pet Food", "Health Supplements"],
        "attributes": {
            "brand": ["Nestle", "Unilever", "Kraft", "Pepsi", "Colgate"],
            "weight": ["500g", "1kg", "2L", "12oz", "24pack"],
            "flavor": ["Original", "Chocolate", "Vanilla", "Spicy"],
            "packaging": ["Bottle", "Can", "Packet", "Jar"]
        }
    },
    "Furniture & Home": {
        "categories": ["Living Room", "Bedroom", "Kitchen", "Bathroom", "Office", "Outdoor", "Lighting", "Storage",
                       "Decor", "Mattresses"],
        "attributes": {
            "material": ["Wood", "Metal", "Glass", "Fabric"],
            "color": ["Brown", "Black", "White", "Gray"],
            "size": ["Small", "Medium", "Large", "King"],
            "style": ["Modern", "Classic", "Rustic"],
            "capacity": ["50kg", "100kg", "200kg"]
        }
    },
    "Automotive & Bikes": {
        "categories": ["Car Parts", "Bike Parts", "Accessories", "Tools", "Safety Gear", "Performance Upgrades",
                       "Cleaning Products", "Storage", "Electronics", "Tires"],
        "attributes": {
            "part_type": ["Engine", "Brake", "Suspension"],
            "brand": ["Bosch", "Michelin"],
            "size": ["Small", "Medium", "Large"],
            "compatibility": ["Car", "Bike"],
            "material": ["Steel", "Rubber"]
        }
    },
    "Beauty & Wellness": {
        "categories": ["Skincare", "Makeup", "Hair Care", "Fragrances", "Bath & Body", "Oral Care", "Nail Care",
                       "Wellness Supplements", "Tools", "Men’s Grooming"],
        "attributes": {
            "type": ["Cream", "Lipstick", "Shampoo"],
            "brand": ["L’Oreal", "Maybelline"],
            "size": ["50ml", "100ml", "200ml"],
            "scent": ["Floral", "Citrus"],
            "skin_type": ["Dry", "Oily"]
        }
    },
    "Sports & Outdoors": {
        "categories": ["Team Sports", "Fitness", "Camping", "Fishing", "Hiking", "Cycling", "Water Sports",
                       "Winter Sports", "Hunting", "Yoga"],
        "attributes": {
            "type": ["Ball", "Dumbbell", "Tent"],
            "brand": ["Nike", "Adidas"],
            "size": ["S", "M", "L"],
            "material": ["Polyester", "Steel"],
            "weight": ["1kg", "2kg"]
        }
    },
    "Baby & Kids": {
        "categories": ["Clothing", "Toys", "Nursery", "Feeding", "Diapering", "Safety", "Books", "Furniture", "Gear",
                       "Health"],
        "attributes": {
            "age_group": ["Infant", "Toddler", "Child"],
            "brand": ["Fisher-Price", "Gerber"],
            "size": ["0-3M", "3-6M"],
            "material": ["Cotton", "Plastic"],
            "safety_rating": ["A+", "A"]
        }
    },
    "Jewelry & Accessories": {
        "categories": ["Necklaces", "Earrings", "Rings", "Bracelets", "Watches", "Hair Accessories", "Belts",
                       "Sunglasses", "Bags", "Custom Jewelry"],
        "attributes": {
            "material": ["Gold", "Silver"],
            "color": ["Gold", "Silver"],
            "size": ["S", "M", "L"],
            "style": ["Classic", "Modern"],
            "gemstone": ["Diamond", "Ruby"]
        }
    },
    "Pet Supplies": {
        "categories": ["Food", "Toys", "Grooming", "Beds", "Collars & Leashes", "Carriers", "Health", "Training",
                       "Aquariums", "Clothing"],
        "attributes": {
            "pet_type": ["Dog", "Cat"],
            "brand": ["Pedigree", "Whiskas"],
            "size": ["S", "M", "L"],
            "material": ["Plastic", "Fabric"],
            "flavor": ["Chicken", "Beef"]
        }
    }
}

base_url = "https://rbmsoft.ai/"


# Generate random 384-dimensional vector for embedding
def generate_random_vector(dimension=384):
    return [random.uniform(-1.0, 1.0) for _ in range(dimension)]


# Generate catalog data for training
logger.info("Generating catalog data for training...")
for store_name, store_data in store_types.items():
    catalog = Catalog(
        name=store_name,
        dynamic_attributes={random.choice(["target_demographic", "tech_level", "focus_area"]): random.choice(
            ["All Ages", "High-End", "Health"])}
    )
    session.add(catalog)

    for cat_name in store_data["categories"]:
        category = Category(
            name=cat_name,
            description=f"Items for {cat_name.lower()}",
            dynamic_attributes={random.choice(["seasonal_focus", "release_year", "usage"]): random.choice(
                ["All-Season", "2025", "Daily"])}
        )
        catalog.categories.append(category)
        session.add(category)

        for _ in range(250):
            product = Product(
                category=category,
                name=f"{random.choice(store_data['attributes'].get('brand', ['Generic']) + ['']) if 'brand' in store_data['attributes'] else ''} {random.choice(['T-Shirt', 'Phone', 'Milk', 'Sofa', 'Filter', 'Moisturizer', 'Ball', 'Onesie', 'Necklace', 'Food'])}",
                description=f"{random.choice(['Soft', 'High-performance', 'Fresh', 'Sturdy', 'Durable'])} item",
                rating=round(random.uniform(3.5, 5.0), 1),
                popularity=random.randint(10, 200),
                dynamic_attributes={random.choice(list(store_data['attributes'].keys())): random.choice(
                    store_data['attributes'][random.choice(list(store_data['attributes'].keys()))])},
                embedding=generate_random_vector()
            )
            session.add(product)

            num_skus = random.randint(1, 5)
            for _ in range(num_skus):
                sku = SKU(
                    product=product,
                    sku_code=f"{product.name.replace(' ', '-')}-{random.choice(store_data['attributes'].get('size', ['One-Size']))}-{random.choice(store_data['attributes'].get('color', ['Black']))}-{random.choice(store_data['attributes'].get('type', ['Standard'])).upper()}",
                    price=round(random.uniform(5, 2000), 2),  # Random price for training
                    stock=random.randint(0, 100),
                    dynamic_attributes={k: random.choice(v) for k, v in store_data['attributes'].items() if
                                        k in ['size', 'color', 'gender', 'storage', 'weight', 'flavor']},
                    embedding=generate_random_vector()
                )
                session.add(sku)

# Commit to database
session.commit()

# Fetch data for training
logger.info("Fetching data for training...")
skus = session.query(SKU).all()
data = []
for sku in skus:
    row = {
        "category_name": sku.product.category.name,
        "popularity": sku.product.popularity,
        "price": sku.price
    }
    # Flatten dynamic_attributes
    for key, value in sku.dynamic_attributes.items():
        row[f"attr_{key}"] = value
    data.append(row)

# Convert to DataFrame
df = pd.DataFrame(data)
logger.info(f"Prepared {len(df)} rows for training.")

# Prepare features and target
features = [col for col in df.columns if col != "price"]
X = df[features].copy()
y = df["price"]

# Convert categorical columns to numeric (e.g., one-hot encoding)
X = pd.get_dummies(X, columns=[col for col in X.columns if X[col].dtype == "object"])
logger.info(f"Feature matrix shape: {X.shape}")

# Train XGBoost model
logger.info("Training XGBoost model...")
dtrain = xgb.DMatrix(X, label=y)
params = {
    "objective": "reg:squarederror",
    "max_depth": 3,
    "eta": 0.1,
    "subsample": 0.8,
    "colsample_bytree": 0.8
}
model = xgb.train(params, dtrain, num_boost_round=100)

# Save the model
model.save_model("price_model.json")
logger.info("Saved model to price_model.json")

session.close()
logger.info("Training complete.")