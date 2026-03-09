import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split


def train_eta_model(data_path, save_path="trained_models/eta_model.pkl"):
    df = pd.read_csv(data_path)

    # Calculate target: delivery duration in hours
    df['shipped_at'] = pd.to_datetime(df['shipped_at'])
    df['delivered_at'] = pd.to_datetime(df['delivered_at'])
    df['delivery_hours'] = (df['delivered_at'] - df['shipped_at']).dt.total_seconds() / 3600

    # Select relevant features (can be expanded)
    df = pd.get_dummies(df, columns=['carrier', 'origin_city', 'destination_city', 'weather_condition'],
                        drop_first=True)
    features = df.drop(columns=['order_id', 'shipped_at', 'delivered_at', 'delivery_hours'])
    target = df['delivery_hours']

    X_train, X_test, y_train, y_test = train_test_split(features, target, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    joblib.dump((model, features.columns.tolist()), save_path)
    print(f"Model trained and saved to {save_path}")


# Load model and its feature list
model, feature_columns = joblib.load("trained_models/eta_model.pkl")


def predict_eta(input_features: dict):
    """
    Accepts dict with features like:
    {
        "distance_km": 250,
        "carrier_speed": 50,
        "weight_kg": 2.5,
        "origin_city": "Delhi",
        "destination_city": "Mumbai",
        "carrier": "BlueDart",
        "weather_condition": "Rainy"
    }
    Returns: ETA in hours
    """
    df = pd.DataFrame([input_features])
    df_encoded = pd.get_dummies(df)

    # Add any missing columns (as zeros)
    for col in feature_columns:
        if col not in df_encoded.columns:
            df_encoded[col] = 0

    # Reorder columns to match model input
    df_encoded = df_encoded[feature_columns]

    # Predict ETA
    prediction = model.predict(df_encoded)[0]
    return round(prediction, 2)
