import faiss
import json
from sentence_transformers import SentenceTransformer

# Load and index
data_path = "data/catalog.json"
with open(data_path, "r") as f:
    catalog = json.load(f)

texts = [item["title"] for item in catalog]
model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(texts)

index = faiss.IndexFlatL2(embeddings[0].shape[0])
index.add(embeddings)

def search_vector(query_vec, top_k=5):
    D, I = index.search([query_vec], top_k)
    return [catalog[i] for i in I[0]]
