# In a training script or Jupyter:
from models.eta_predictor import train_eta_model
from models.variant_model import train_variant_model

train_eta_model("sample_data/eta_data.csv", save_path="trained_models/eta_model.pkl")
train_variant_model("sample_data/variant_data.csv", save_path="trained_models/variant_model.pkl")
