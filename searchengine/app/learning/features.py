# app/learning/features.py

import numpy as np
import re

def clean_text(text):
    return re.sub(r"[^\w\s]", "", text.lower().strip())

def extract_features(query, product):
    query_tokens = set(clean_text(query).split())
    title_tokens = set(clean_text(product.get("name", "")).split())
    desc_tokens = set(clean_text(product.get("description", "")).split())

    token_overlap = len(query_tokens & (title_tokens | desc_tokens)) / max(len(query_tokens), 1)

    return {
        "query_length": len(query_tokens),
        "token_overlap": token_overlap,
        "popularity": product.get("popularity", 0),
        "rating": product.get("rating", 0.0),
    }

def batch_extract(query, product_list):
    return [extract_features(query, p) for p in product_list]
