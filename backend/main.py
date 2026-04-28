# main.py

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os

from schemas.input_schema import UserInput
from schemas.output_schema import FinalOutput
from services.pipeline import run_pipeline


app = FastAPI(title="OSIT AI Farming API 🚜")

# =========================
# CORS (for frontend later)
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# Root Endpoint
# =========================
@app.get("/")
def root():
    return {"message": "Welcome to OSIT AI Farming API 🚜"}


# =========================
# Main Prediction Endpoint
# =========================
@app.post("/predict", response_model=FinalOutput)
def predict(data: UserInput):
    result = run_pipeline(data.dict())
    return result


# =========================
# Image Upload Endpoint
# =========================
@app.post("/predict-with-image", response_model=FinalOutput)
def predict_with_image(
    lat: float,
    lon: float,
    file: UploadFile = File(...)
):
    file_path = f"temp_{file.filename}"
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    data = {
        "lat": lat,
        "lon": lon,
        "image": file_path
    }

    result = run_pipeline(data)

    # Clean up file
    os.remove(file_path)

    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)