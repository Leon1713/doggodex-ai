import os
import json
import tempfile
import urllib.request
import numpy as np

from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse

from tensorflow.keras.models import load_model
from tensorflow.keras.utils import load_img, img_to_array
from tensorflow.keras.applications.efficientnet import preprocess_input

#Configs
IMG_SIZE = (224, 224)

MODEL_URL = "https://github.com/Minggjl/DOGGODEX_AI/releases/download/V2.0.0/breed_efficientnetb0_V1.keras"
CLASS_MAP_URL = "https://github.com/Minggjl/DOGGODEX_AI/releases/download/V2.0.0/breed_classes.json"

MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

model_path = os.path.join(MODEL_DIR, "breed_efficientnetb0_V1.keras")
class_map_path = os.path.join(MODEL_DIR, "breed_classes.json")

# Download Helper Function
def download_file(url, destination):
    if not os.path.exists(destination):
        print(f"Downloading {destination} from GitHub...")
        try:
            urllib.request.urlretrieve(url, destination)
            print(f"Downloaded {destination} successfully.")
        except Exception as e:
            raise RuntimeError(
                f"Failed to download {url}. Error: {e}\n"
                f"Please make sure the GitHub URLs are correct and public."
            )
    else:
        print(f"{destination} already exists.")

download_file(MODEL_URL, model_path)
download_file(CLASS_MAP_URL, class_map_path)

#Load Model and Class Mappers
model = load_model(model_path, compile=False)

with open(class_map_path, "r") as f:
    class_map = json.load(f)

print("Model loaded successfully.")
print("Number of classes:", len(class_map))

#FASTAPI App 
app = FastAPI(title="Doggodex Breed Model API")

#Helper Functions
def preprocess_image(image_path):
    img = load_img(image_path, target_size=IMG_SIZE)
    img_array = img_to_array(img).astype("float32")
    img_array = np.expand_dims(img_array, axis=0)
    img_array = preprocess_input(img_array)
    return img_array

def predict_image(image_path):
    img_array = preprocess_image(image_path)
    preds = model.predict(img_array, verbose=0)[0]

    top_idx = int(np.argmax(preds))
    top_label = class_map[str(top_idx)]
    top_conf = float(preds[top_idx])

    top3_indices = preds.argsort()[-3:][::-1]
    top3_sum = preds[top3_indices].sum()

    top3_results = []
    for idx in top3_indices:
        label = class_map[str(idx)]
        raw_percent = float(preds[idx] * 100.0)
        norm_percent = float((preds[idx] / top3_sum) * 100.0) if top3_sum > 0 else 0.0

        top3_results.append({
            "label": label,
            "raw_percent": raw_percent,
            "normalized_top3_percent": norm_percent
        })

    result_payload = {
        "top_prediction": {
            "label": top_label,
            "confidence": top_conf
        },
        "top_3": top3_results
    }

    return result_payload

# Routes
@app.get("/")
def root():
    return {"message": "Doggodex Breed Model API is running"}

@app.get("/ping")
def ping():
    return {"message": "model api connected"}

@app.post("/predict-breed")
async def predict_breed(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename)[1] if file.filename else ".jpg"

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(await file.read())
        temp_path = temp_file.name

    try:
        result_payload = predict_image(temp_path)
        return JSONResponse(result_payload)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
