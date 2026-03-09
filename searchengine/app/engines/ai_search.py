import os

import psycopg2
import whisper
from sentence_transformers import SentenceTransformer

from app.config.env_config import DB_URL
import faiss
import json
import numpy as np
from app.ai_vector.model_loader import get_model

# Load boost/bury rules
with open("app/config/boost_rules.json") as f:
    boost_rules = json.load(f)

# Load embedding model once
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# Path config
BASE_INDEX_DIR = "ai_index"
BASE_META_DIR = "ai_metadata"


def parse_nlp_query(query):
    """Very basic NLP parser (you can upgrade later)"""
    filters = {}
    if "mens" in query.lower():
        filters["gender"] = "men"
    if "xxl" in query.lower():
        filters["size"] = "XXL"
    return filters


def handle_search(query, store_id="store1", catalog="sku"):
    index_name = f"{store_id}_{catalog}"
    filters = parse_nlp_query(query)
    boost_ids = boost_rules.get(store_id, {}).get("boost", [])
    bury_ids = boost_rules.get(store_id, {}).get("bury", [])

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    base_query = f"""
        SELECT id, name, description, dynamic_attributes
        FROM publishing.skus
        WHERE is_head = TRUE
          AND to_tsvector('english', coalesce(name, '') || ' ' || coalesce(description, '')) @@ plainto_tsquery(%s)
    """

    query_params = [query]

    if filters.get("gender"):
        base_query += " AND LOWER(dynamic_attributes->>'gender') = %s"
        query_params.append(filters["gender"])
    if filters.get("size"):
        base_query += " AND LOWER(dynamic_attributes->>'size') = %s"
        query_params.append(filters["size"])

    base_query += " LIMIT 100"
    cur.execute(base_query, query_params)
    rows = cur.fetchall()

    results = []
    for row in rows:
        result = {
            "id": row[0],
            "name": row[1],
            "description": row[2],
            "dynamic_attributes": row[3]
        }
        if result["id"] in boost_ids:
            result["score"] = 100
        elif result["id"] in bury_ids:
            result["score"] = -1
        else:
            result["score"] = 0
        results.append(result)

    results.sort(key=lambda x: -x["score"])
    return {"engine": "SearchIQ", "results": results}


def search_faiss(query, store_id, catalog_name="sku", top_k=10):
    index_name = f"{store_id}_{catalog_name}"
    index_path = os.path.join(BASE_INDEX_DIR, f"{index_name}.faiss")
    metadata_path = os.path.join(BASE_META_DIR, f"{index_name}.json")

    # Check existence
    if not os.path.exists(index_path) or not os.path.exists(metadata_path):
        return {"error": f"FAISS index or metadata not found for {index_name}"}

    # Load FAISS index and metadata
    index = faiss.read_index(index_path)
    with open(metadata_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    # Convert query to embedding
    embedding = embedding_model.encode([query])
    D, I = index.search(np.array(embedding).astype('float32'), top_k)

    results = []
    for idx in I[0]:
        if idx < len(metadata):
            results.append(metadata[idx])

    return {
        "engine": "SearchIQ-AI",
        "results": results,
        "query": query,
        "store_id": store_id,
        "catalog": catalog_name,
        "match_count": len(results)
    }


from werkzeug.utils import secure_filename

# Load model once
voice_model = whisper.load_model("base")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def transcribe_audio(audio_file_path):
    result = voice_model.transcribe(audio_file_path)
    return result['text']


def handle_voice_search(audio_file, store_id="default", catalog="sku"):
    filename = secure_filename(audio_file.filename)
    path = os.path.join(UPLOAD_DIR, filename)
    audio_file.save(path)

    # Transcribe to text
    query_text = transcribe_audio(path)

    # Use AI/NLP search pipeline
    result = search_faiss(query_text, store_id=store_id, catalog_name=catalog)

    result["transcription"] = query_text
    return result
