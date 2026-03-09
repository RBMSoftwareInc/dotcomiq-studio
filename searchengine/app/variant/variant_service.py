# File: app/variant/services/variant_service.py
from app import get_db
from app.variant.utils import group_variants


def detect_variants(payload):
    store_id = payload["store_id"]
    catalog_id = payload["catalog_id"]

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, name, dynamic_attributes
        FROM publishing.products
        WHERE is_head = TRUE AND catalog_id = %s
    """, (catalog_id,))
    products = cur.fetchall()

    variant_groups = group_variants(products)

    # Insert grouping results into variant_groups table
    group_id = 0
    for group in variant_groups:
        group_id += 1
        for prod in group:
            cur.execute("""
                INSERT INTO searchiq.variant_groups (product_id, group_id, store_id)
                VALUES (%s, %s, %s)
            """, (prod['id'], group_id, store_id))
    conn.commit()

    return {"status": "ok", "grouped_variants": variant_groups}


def get_variant_group(group_id):
    cur = get_db().cursor()
    cur.execute("""
        SELECT * FROM searchiq.variant_groups
        WHERE group_id = %s
    """, (group_id,))
    return {"group": cur.fetchall()}


def list_variant_groups():
    cur = get_db().cursor()
    cur.execute("SELECT DISTINCT group_id FROM searchiq.variant_groups")
    return {"groups": [row[0] for row in cur.fetchall()]}
