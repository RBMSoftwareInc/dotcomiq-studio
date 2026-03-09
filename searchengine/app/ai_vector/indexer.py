import faiss
import psycopg2
import numpy as np
from app.ai_vector.model_loader import get_model


def fetch_records_from_postgres(db_url, store_id):
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    cur.execute("""
        SELECT sku.id, sku.sku_code, prod.name, prod.description,
               cat.name AS category_name, cat.id AS category_id,
               cat.catalog_id, prod.dynamic_attributes::text, sku.dynamic_attributes::text
        FROM publishing.skus sku
        JOIN publishing.products prod ON sku.product_id = prod.id
        JOIN publishing.categories cat ON prod.category_id = cat.id
        WHERE sku.is_head = TRUE AND prod.is_head = TRUE AND cat.is_head = TRUE
    """)
    return cur.fetchall()


def run_ai_indexing(store_id, db_url, model_name="all-MiniLM-L6-v2"):
    model = get_model(model_name)
    records = fetch_records_from_postgres(db_url, store_id)

    if not records:
        return {"error": "No records found."}

    texts, metadata = [], []
    for row in records:
        text = f"{row[2]} {row[3]} in category {row[4]}"
        texts.append(text)
        metadata.append({
            "sku_id": row[0],
            "sku_code": row[1],
            "product_name": row[2],
            "description": row[3],
            "category": row[4],
            "catalog_id": row[6],
            "product_attrs": row[7],
            "sku_attrs": row[8]
        })

    embeddings = model.encode(texts)
    dimension = embeddings[0].shape[0]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings).astype("float32"))

    # Save for retrieval
    faiss.write_index(index, f"faiss_index_{store_id}.index")
    with open(f"meta_{store_id}.json", "w") as f:
        import json
        json.dump(metadata, f)

    return {"store_id": store_id, "indexed": len(records), "status": "success"}
