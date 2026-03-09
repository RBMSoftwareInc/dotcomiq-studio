from typing import Any

from flask import Blueprint, request, jsonify, current_app
from sentence_transformers import SentenceTransformer, InputExample, losses
from torch.utils.data import DataLoader
import psycopg2
import spacy
import pandas as pd
import json
import os
from uuid import uuid4
import lightgbm as lgb
from sqlalchemy import func

from extensions import db
from sqlalchemy.orm import Session
from db.catalog_models import Catalog, Category, Product, SKU, Pricing, Image, Promotion

smart_search_bp = Blueprint('smart-search', __name__)

# Load spaCy and SentenceTransformer models (these are fine at module level)
nlp = spacy.load("en_core_web_sm")
model = SentenceTransformer('all-MiniLM-L6-v2')
ranker = None
scaler = None


def fine_tune_model(session, cursor):
    cursor.execute("SELECT p.name, p.description, s.attributes FROM products p JOIN skus s ON p.id = s.product_id")
    examples = [InputExample(texts=[f"{name} {desc or ''} {json.dumps(attrs)}"]) for name, desc, attrs in
                cursor.fetchall()]
    train_dataloader = DataLoader(examples, shuffle=True, batch_size=16)
    train_loss = losses.MultipleNegativesRankingLoss(model)
    model.fit(train_objectives=[(train_dataloader, train_loss)], epochs=1, warmup_steps=100)
    model.save("fine_tuned_model")


def train_ranker(cursor, scaler):
    cursor.execute(
        "SELECT s.id, s.price, p.rating, p.popularity, s.stock FROM skus s JOIN products p ON s.product_id = p.id")
    df = pd.DataFrame(cursor.fetchall(), columns=['id', 'price', 'rating', 'popularity', 'stock'])
    cursor.execute("SELECT sku_id, COUNT(*) as clicks FROM interactions WHERE action='click' GROUP BY sku_id")
    clicks = {row[0]: row[1] for row in cursor.fetchall()}
    df['relevance'] = df['id'].map(clicks).fillna(0)
    X, y = scaler.fit_transform(df[['price', 'rating', 'popularity', 'stock']].fillna(0)), df['relevance'].values
    ranker = lgb.LGBMRanker(objective="lambdarank", metric="ndcg", n_estimators=100, learning_rate=0.1)
    ranker.fit(X, y, group=[len(y)])
    return ranker, scaler


def parse_entities(query):
    doc = nlp(query)
    entities = {ent.label_: ent.text for ent in doc.ents}
    sizes = [token.text.lower() for token in doc if token.text.lower() in {'xxl', 'xl', 'l', 'm', 's'}]
    query_text = ' '.join(token.text for token in doc if not token.is_stop)
    return entities, sizes, query_text


@smart_search_bp.route('/ingest_catalog', methods=['POST'])
def ingest_catalog():
    # Declare global variables at the start of the function
    global model, ranker, scaler

    # Create database session and psycopg2 connection within app context
    with current_app.app_context():
        engine = db.get_engine()
        session = Session(engine)
        conn = psycopg2.connect(dbname="ai_playground", user="rbmsoft", password="", host="localhost", port="5432")
        cursor = conn.cursor()

    try:
        catalog_data = json.load(open(request.json.get('file_path', 'catalog.json'), 'r'))
        for item in catalog_data.get('catalogs', []):
            session.merge(Catalog(**item))
        for item in catalog_data.get('categories', []):
            session.merge(Category(**item))
        for item in catalog_data.get('products', []):
            session.merge(Product(**item))
        for item in catalog_data.get('skus', []):
            session.merge(SKU(**item))
        for item in catalog_data.get('pricing', []):
            session.merge(Pricing(**item))
        for item in catalog_data.get('images', []):
            session.merge(Image(**item))
        for item in catalog_data.get('promotions', []):
            session.merge(Promotion(**item))

        # Generate embeddings using the global model
        for prod in session.query(Product).all():
            text = f"{prod.name} {prod.description or ''}"
            prod.embedding = model.encode(text).tolist()
        for sku in session.query(SKU).all():
            text = f"{sku.product.name} {sku.product.description or ''} {json.dumps(sku.attributes)}"
            sku.embedding = model.encode(text).tolist()

        session.commit()

        # Train models after ingesting data
        if not os.path.exists("fine_tuned_model"):
            fine_tune_model(session, cursor)
        # Reassign the global model after fine-tuning
        model = SentenceTransformer("fine_tuned_model")

        # Initialize ranker and scaler
        ranker, scaler = train_ranker(cursor, scaler)

        conn.commit()
        return jsonify({"message": "Catalog ingested and models trained"}), 200
    except Exception as e:
        session.rollback()
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()
        session.close()


@smart_search_bp.route('/search', methods=['POST'])
def smart_search():
    # Create database session and psycopg2 connection within app context
    with current_app.app_context():
        engine = db.get_engine()
        session = Session(engine)
        conn = psycopg2.connect(dbname="ai_playground", user="rbmsoft", password="", host="localhost", port="5432")
        cursor = conn.cursor()

    try:
        data = request.get_json()
        entities, sizes, query_text = parse_entities(data.get('query', ''))
        filters: Any = data.get('filters', {})
        query_embedding = model.encode(query_text).tolist()

        results = session.query(SKU, Product, Category).join(Product).join(Category).filter(SKU.stock > 0)
        if filters.get('category'):
            results = results.filter(Category.name == filters['category'])
        if sizes:
            results = results.filter(SKU.attributes['size'].in_(sizes))
        if entities.get('MONEY'):
            results = results.filter(SKU.price <= float(entities['MONEY'].replace('$', '')))
        results = results.order_by(func.cosine_distance(SKU.embedding, query_embedding)).limit(50).all()

        df = pd.DataFrame([(s.id, s.sku_code, s.price, s.stock, s.attributes, p.id, p.name, p.description, p.rating,
                            p.popularity, c.name) for s, p, c in results],
                          columns=['sku_id', 'sku_code', 'price', 'stock', 'attributes', 'prod_id', 'name',
                                   'description', 'rating', 'popularity', 'category'])
        if df.empty:
            return jsonify({"products": [], "query_id": str(uuid4())}), 200

        X = scaler.transform(df[['price', 'rating', 'popularity', 'stock']].fillna(0))
        df['score'] = ranker.predict(X)
        top_results = df.sort_values('score', ascending=False).head(10).to_dict(orient='records')

        query_id = str(uuid4())
        cursor.execute("INSERT INTO interactions (query, action) VALUES (%s, %s)", (data.get('query'), "search"))
        conn.commit()
        return jsonify({"products": top_results, "query_id": query_id}), 200
    except Exception as e:
        session.rollback()
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()
        session.close()


@smart_search_bp.route('/log_interaction', methods=['POST'])
def log_interaction():
    # Declare global variables at the start of the function
    global ranker, scaler

    # Create psycopg2 connection within app context
    with current_app.app_context():
        conn = psycopg2.connect(dbname="ai_playground", user="rbmsoft", password="", host="localhost", port="5432")
        cursor = conn.cursor()

    try:
        data = request.get_json()
        cursor.execute(
            "UPDATE interactions SET sku_id = %s, action = %s WHERE query = (SELECT query FROM interactions WHERE id = %s)",
            (data.get('sku_id'), data.get('action', 'click'), data.get('query_id'))
        )
        conn.commit()

        # Retrain ranker after logging interaction
        ranker, scaler = train_ranker(cursor, scaler)

        return jsonify({"message": "Interaction logged"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()
