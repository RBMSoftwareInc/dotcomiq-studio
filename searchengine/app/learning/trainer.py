# app/learning/trainer.py

import pandas as pd
import lightgbm as lgb
from app.learning.features import extract_features
from app.learning.model_store import save_model
from app.config.logs_dao import get_click_logs_with_positions  # Assume this DAO is present

def train_reranker():
    logs = get_click_logs_with_positions()

    X, y, qid = [], [], []
    current_qid = 0

    for log in logs:
        query = log['query']
        products = log['results']  # list of product dicts
        for i, p in enumerate(products):
            features = extract_features(query, p)
            X.append(list(features.values()))
            y.append(1 if i == log['clicked_position'] else 0)
            qid.append(current_qid)
        current_qid += 1

    df = pd.DataFrame(X, columns=['query_length', 'token_overlap', 'popularity', 'rating'])
    train_set = lgb.Dataset(df, label=y, group=qid)

    model = lgb.train({}, train_set, num_boost_round=50)
    save_model(model)

    return {"status": "success", "logs_used": len(logs)}
