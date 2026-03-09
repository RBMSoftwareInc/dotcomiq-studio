import numpy as np
from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input
from tensorflow.keras.preprocessing import image
from sklearn.metrics.pairwise import cosine_similarity
from tensorflow.keras.applications import MobileNetV2
import os
from PIL import Image

model = MobileNetV2(
    weights="imagenet",
    include_top=False,
    pooling='avg',
    input_shape=(224, 224, 3)
)
image_size = (224, 224)


def extract_embedding(img_path):
    img = image.load_img(img_path, target_size=image_size)
    x = image.img_to_array(img)
    x = np.expand_dims(x, axis=0)
    x = preprocess_input(x)
    features = model.predict(x)
    return features.flatten()


def find_similar_images(query_embedding, reference_embeddings, top_n=3):
    similarities = cosine_similarity([query_embedding], reference_embeddings)[0]
    top_indices = np.argsort(similarities)[::-1][:top_n]
    return top_indices, similarities[top_indices]
