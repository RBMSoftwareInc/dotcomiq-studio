import random
import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from db.cms_catalog_models import Catalog, Category, Product, SKU, Image
from faker import Faker

fake = Faker()

# Database connection – update this as needed
engine = create_engine('postgresql://rbmsoft@localhost:5432/ai_playground')
session = Session(bind=engine)

# 🔁 Your full store types dictionary here (abbreviated below, insert full version)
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

# Configuration
products_per_category = 100
skus_per_product = 2
created_by = "auto_seed"
project_id = None
locked_by = None

global_counter = 0

for store_index, (store_name, data) in enumerate(store_types.items()):
    catalog = Catalog(
        name=f"{store_name} Catalog",
        dynamic_attributes={"industry": store_name},
        start_date=datetime.utcnow(),
        end_date=None,
        version_id=1,
        live_version=1,
        working_version=1,
        status="published",
        is_head=True,
        created_by=created_by,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        project_id=project_id,
        locked_by=locked_by
    )
    session.add(catalog)
    session.flush()

    for category_name in data["categories"]:
        category = Category(
            catalog_id=catalog.id,
            name=category_name,
            description=fake.sentence(),
            dynamic_attributes={"seeded_from": store_name},
            start_date=datetime.utcnow(),
            end_date=None,
            version_id=1,
            live_version=1,
            working_version=1,
            status="published",
            is_head=True,
            created_by=created_by,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            project_id=project_id,
            locked_by=locked_by
        )
        session.add(category)
        session.flush()

        for _ in range(products_per_category):
            global_counter += 1
            product_name = f"{category_name.split()[0]}_{uuid.uuid4().hex[:6]}"
            product = Product(
                category_id=category.id,
                name=product_name,
                description=fake.text(max_nb_chars=100),
                rating=round(random.uniform(2.5, 5.0), 2),
                popularity=random.randint(0, 1000),
                dynamic_attributes={
                    k: random.choice(v) for k, v in data["attributes"].items()
                },
                start_date=datetime.utcnow(),
                end_date=None,
                version_id=1,
                live_version=1,
                working_version=1,
                status="published",
                is_head=True,
                created_by=created_by,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                project_id=project_id,
                locked_by=locked_by
            )
            session.add(product)
            session.flush()

            for i in range(skus_per_product):
                sku = SKU(
                    product_id=product.id,
                    sku_code=f"{product_name[:12]}_{i}",
                    price=round(random.uniform(49, 4999), 2),
                    stock=random.randint(10, 250),
                    dynamic_attributes={
                        "color": random.choice(data["attributes"].get("color", ["Black"])),
                        "size": random.choice(data["attributes"].get("size", ["M"]))
                    },
                    start_date=datetime.utcnow(),
                    end_date=None,
                    version_id=1,
                    live_version=1,
                    working_version=1,
                    status="published",
                    is_head=True,
                    created_by=created_by,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                    project_id=project_id,
                    locked_by=locked_by
                )
                session.add(sku)

            image = Image(
                product_id=product.id,
                sku_id=None,
                url=f"https://picsum.photos/400/30{global_counter}/?product,tech",
                alt_text="Dynamic product image",
                is_primary=True,
                dynamic_attributes={},
                start_date=datetime.utcnow(),
                end_date=None,
                version_id=1,
                live_version=1,
                working_version=1,
                status="published",
                is_head=True,
                created_by=created_by,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                project_id=project_id,
                locked_by=locked_by
            )
            session.add(image)

    session.commit()
    print(f"✅ Catalog seeded for: {store_name}")

session.close()
print("🎉 Seeded all catalogs, categories, products, SKUs, and images!")
