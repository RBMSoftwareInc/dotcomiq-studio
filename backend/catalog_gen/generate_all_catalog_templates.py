import random
import uuid
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from db.catalog_models import Base, Product, SKU, Category, Catalog

import logging

# Set up logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('catalog_generation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
# Database setup (replace with your connection string)
engine = create_engine('postgresql://rbmsoft@localhost:5432/ai_playground')
Base.metadata.create_all(engine)
session = Session(engine)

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

# Generate catalog
base_url = "https://rbmsoft.ai/"

# Generate and save to database
catalogs = []
logger.info("Starting catalog generation...")
for store_name, store_data in store_types.items():
    catalog = Catalog(
        name=store_name,
        dynamic_attributes={random.choice(["target_demographic", "tech_level", "focus_area"]): random.choice(
            ["All Ages", "High-End", "Health"])}
    )
    session.add(catalog)
    logger.debug(f"Created catalog: ID={catalog.id}, Name={catalog.name}")

    for cat_idx, cat_name in enumerate(store_data["categories"], 1):
        category = Category(
            name=cat_name,
            description=f"Items for {cat_name.lower()}",
            dynamic_attributes={random.choice(["seasonal_focus", "release_year", "usage"]): random.choice(
                ["All-Season", "2025", "Daily"])}
        )
        session.add(category)
        catalog.categories.append(category)
        logger.debug(f"Created category: ID={category.id}, Name={category.name}, Catalog ID={catalog.id}")

        for _ in range(250):  # 250 products per category
            with session.no_autoflush:  # Prevent autoflush during count
                prod_id = session.query(Product).count() + 1
            product = Product(
                category_id=category.id,
                name=f"{random.choice(store_data['attributes'].get('brand', ['Generic']) + ['']) if 'brand' in store_data['attributes'] else ''} {random.choice(['T-Shirt', 'Phone', 'Milk', 'Sofa', 'Filter', 'Moisturizer', 'Ball', 'Onesie', 'Necklace', 'Food'])}",
                description=f"{random.choice(['Soft', 'High-performance', 'Fresh', 'Sturdy', 'Durable'])} item",
                rating=round(random.uniform(3.5, 5.0), 1),
                popularity=random.randint(10, 200),
                dynamic_attributes={random.choice(list(store_data['attributes'].keys())): random.choice(
                    store_data['attributes'][random.choice(list(store_data['attributes'].keys()))])}
            )
            session.add(product)
            category.products.append(product)
            logger.debug(f"Created product: ID={product.id}, Name={product.name}, Category ID={category.id}")

            num_skus = random.randint(1, 5)
            for _ in range(num_skus):
                with session.no_autoflush:  # Prevent autoflush during count
                    sku_id = session.query(SKU).count() + 1
                sku = SKU(
                    product_id=product.id,
                    sku_code=f"{product.name.replace(' ', '-')}-{random.choice(store_data['attributes'].get('size', ['One-Size']))}-{random.choice(store_data['attributes'].get('color', ['Black']))}-{random.choice(store_data['attributes'].get('type', ['Standard'])).upper()}",
                    dynamic_attributes={k: random.choice(v) for k, v in store_data['attributes'].items() if
                                        k in ['size', 'color', 'gender', 'storage', 'weight', 'flavor']}
                )
                session.add(sku)
                product.skus.append(sku)
                logger.debug(f"Created SKU: ID={sku.id}, Code={sku.sku_code}, Product ID={product.id}")
    catalogs.append(catalog)

# Commit to database
logger.info("Committing to database...")
session.commit()
logger.info("Database commit successful.")

# Optional: Export to JSON (if still needed)
import json

logger.info("Exporting catalogs to JSON...")
catalog_data = []
for catalog in catalogs:
    catalog_dict = catalog.__dict__.copy()
    catalog_dict.pop('_sa_instance_state', None)

    # Serialize relationships
    catalog_dict['categories'] = []
    for category in catalog.categories:
        category_dict = category.__dict__.copy()
        category_dict.pop('_sa_instance_state', None)

        category_dict['products'] = []
        for product in category.products:
            product_dict = product.__dict__.copy()
            product_dict.pop('_sa_instance_state', None)

            product_dict['skus'] = []
            for sku in product.skus:
                sku_dict = sku.__dict__.copy()
                sku_dict.pop('_sa_instance_state', None)
                product_dict['skus'].append(sku_dict)

            category_dict['products'].append(product_dict)

        catalog_dict['categories'].append(category_dict)

    catalog_data.append(catalog_dict)
    logger.debug(f"Serialized catalog to JSON: ID={catalog.id}, Categories={len(catalog.categories)}")

with open("all_catalogs_with_pricing_images.json", "w") as f:
    json.dump({"catalogs": catalog_data}, f, indent=2)
logger.info("JSON export completed successfully.")

session.close()
logger.info("Session closed. Catalog generation complete.")