import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split


def train_variant_model(data_path, save_path="trained_models/variant_model.pkl"):
    df = pd.read_csv(data_path)

    # Select features
    categorical_cols = ['customer_segment', 'time_of_day', 'device_type', 'gender', 'browser', 'platform', 'location']
    numerical_cols = ['num_clicks', 'session_time_minutes']
    target_col = 'variant'

    # One-hot encode categorical features
    df_encoded = pd.get_dummies(df[categorical_cols], drop_first=True)
    df_final = pd.concat([df_encoded, df[numerical_cols]], axis=1)

    # Define target
    y = df[target_col]

    X_train, X_test, y_train, y_test = train_test_split(df_final, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    joblib.dump((model, df_final.columns.tolist()), save_path)
    print(f"Variant model trained and saved to {save_path}")


import pandas as pd
import joblib

# Load model + feature columns
model, feature_columns = joblib.load("trained_models/variant_model.pkl")


def predict_variant(features_dict):
    """
    Accepts a dictionary of user input features.
    Returns the predicted variant.
    """
    input_df = pd.DataFrame([features_dict])

    # One-hot encode same as training
    encoded_df = pd.get_dummies(input_df)

    # Ensure all required columns exist (missing = 0)
    for col in feature_columns:
        if col not in encoded_df.columns:
            encoded_df[col] = 0

    # Reorder to match model
    encoded_df = encoded_df[feature_columns]

    # Predict
    prediction = model.predict(encoded_df)[0]
    return prediction
