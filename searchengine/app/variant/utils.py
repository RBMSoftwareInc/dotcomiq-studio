# File: app/variant/utils.py
from collections import defaultdict
import hashlib


def group_variants(products):
    # Dummy similarity logic using name + size/color
    buckets = defaultdict(list)

    for prod in products:
        dyn = prod[2] or {}
        size = dyn.get("size", "")
        color = dyn.get("color", "")
        base_key = f"{prod[1].lower()}_{size.lower()}_{color.lower()}"
        bucket_key = hashlib.md5(base_key.encode()).hexdigest()[:8]
        buckets[bucket_key].append({"id": prod[0], "name": prod[1], "attributes": dyn})

    return list(buckets.values())


# Migration SQL (searchiq schema):
"""
CREATE TABLE searchiq.variant_groups (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL,
    group_id INTEGER NOT NULL,
    store_id TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
"""
