# app/learning/reranker.py

from app.learning.features import batch_extract
from app.learning.model_store import load_model
import pandas as pd

def rerank_results(query, hits):
    model = load_model()
    if not model:
        return hits  # fallback

    feature_vectors = batch_extract(query, hits)
    df = pd.DataFrame(feature_vectors)
    scores = model.predict(df)

    for i, hit in enumerate(hits):
        hit["score"] = float(scores[i])

    return sorted(hits, key=lambda x: x["score"], reverse=True)
