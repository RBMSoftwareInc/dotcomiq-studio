# preload_embeddings.py
import os
from app import app, db
from models.vss_engine import extract_embedding
from db.db_models import ImageEntry

DATA_DIR = "static/reference"

with app.app_context():
    for fname in os.listdir(DATA_DIR):
        fpath = os.path.join(DATA_DIR, fname)
        if not fname.lower().endswith(('.jpg', '.jpeg', '.png')):
            continue

        embedding = extract_embedding(fpath).tolist()

        img = ImageEntry(
            filename=fname,
            filepath=fpath,
            embedding=embedding
        )
        db.session.add(img)

    db.session.commit()
    print("Reference images loaded.")