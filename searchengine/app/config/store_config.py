# store_catalog_config.py

# Format: store_id → catalog_name (used in index naming)
STORE_CATALOG_MAP = {
    "store1": {"id": 1, "name": "Fashion & Apparel"},
    "store2": {"id": 2, "name": "Electronics & Gadgets"},
    "store3": {"id": 3, "name": "Grocery & Essentials"},
    "store4": {"id": 4, "name": "Furniture & Home"},
    "store5": {"id": 5, "name": "Automotive & Bikes"},
    "store6": {"id": 6, "name": "Beauty & Wellness"},
    "store7": {"id": 7, "name": "Sports & Outdoors"},
    "store8": {"id": 8, "name": "Baby & Kids"},
    "store9": {"id": 9, "name": "Jewelry & Accessories"},
    "store10": {"id": 10, "name": "Pet Supplies"}
}

STORE_ENGINE_MAP = {
    "store1": "algolia",
    "store2": "ai",
    "store3": "ai",
    "store4": "algolia",
    "store5": "ai"
}


def get_search_engine_for_store(store_id):
    return STORE_ENGINE_MAP.get(store_id, "ai")
