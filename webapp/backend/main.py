"""
CVNet-RF Demo — FastAPI Backend
================================
Endpoints:
  GET  /health           → service status
  POST /predict          → classify uploaded I/Q numpy array
  POST /generate         → generate synthetic I/Q + run inference
  GET  /models           → list available models
"""

import io
import os
import time
from typing import List, Optional

import numpy as np
import torch
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from model import load_model, predict, generate_signal, CLASSES

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = FastAPI(
    title="CVNet-RF API",
    description="Real-time RF modulation classification using Complex-Valued CNNs",
    version="1.0.0",
)

ALLOWED_ORIGINS = os.environ.get(
    "ALLOWED_ORIGINS",
    "http://localhost:5173,http://localhost:3000,https://deltatechus.com,https://www.deltatechus.com"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Model registry — loaded once at startup
# ---------------------------------------------------------------------------
device = torch.device(
    "mps"  if torch.backends.mps.is_available() else
    "cuda" if torch.cuda.is_available()          else
    "cpu"
)
print(f"Device: {device}")

MODELS = {}

@app.on_event("startup")
async def startup():
    global MODELS
    for mtype in ("complex", "real"):
        try:
            MODELS[mtype] = load_model(mtype, device)
        except Exception as e:
            print(f"Warning: could not load {mtype} model: {e}")
    print(f"Models loaded: {list(MODELS.keys())}")


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------

class Prediction(BaseModel):
    label: str
    confidence: float

class PredictResponse(BaseModel):
    model: str
    predictions: List[Prediction]
    inference_ms: float
    decision: str
    confidence: float
    iq_i: List[float]     # first 256 I samples for waveform chart
    iq_q: List[float]     # first 256 Q samples for waveform chart

class GenerateRequest(BaseModel):
    modulation: str = "16QAM"
    snr_db: float = 10.0
    model: str = "complex"

class HealthResponse(BaseModel):
    status: str
    device: str
    models_loaded: List[str]


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        device=str(device),
        models_loaded=list(MODELS.keys())
    )


@app.get("/classes")
def get_classes():
    return {"classes": CLASSES}


@app.post("/predict", response_model=PredictResponse)
async def predict_endpoint(
    file: UploadFile = File(...),
    model: str = Form("complex"),
    top_k: int = Form(5),
):
    if model not in MODELS:
        raise HTTPException(status_code=400, detail=f"Model '{model}' not loaded.")

    contents = await file.read()
    try:
        iq = np.load(io.BytesIO(contents))
    except Exception:
        raise HTTPException(status_code=400, detail="File must be a .npy array of shape (2,1024) or (1024,2).")

    t0 = time.perf_counter()
    try:
        preds = predict(MODELS[model], iq, device, top_k=top_k)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    ms = (time.perf_counter() - t0) * 1000

    # Normalise for chart display
    if iq.shape == (1024, 2):
        iq = iq.T
    i_vals = iq[0, :256].tolist()
    q_vals = iq[1, :256].tolist()

    return PredictResponse(
        model=model,
        predictions=[Prediction(**p) for p in preds],
        inference_ms=round(ms, 2),
        decision=preds[0]["label"],
        confidence=round(preds[0]["confidence"] * 100, 1),
        iq_i=i_vals,
        iq_q=q_vals,
    )


@app.post("/generate", response_model=PredictResponse)
async def generate_endpoint(req: GenerateRequest):
    if req.model not in MODELS:
        raise HTTPException(status_code=400, detail=f"Model '{req.model}' not loaded.")

    iq = generate_signal(req.modulation, req.snr_db)

    t0 = time.perf_counter()
    preds = predict(MODELS[req.model], iq, device, top_k=5)
    ms = (time.perf_counter() - t0) * 1000

    return PredictResponse(
        model=req.model,
        predictions=[Prediction(**p) for p in preds],
        inference_ms=round(ms, 2),
        decision=preds[0]["label"],
        confidence=round(preds[0]["confidence"] * 100, 1),
        iq_i=iq[0, :256].tolist(),
        iq_q=iq[1, :256].tolist(),
    )


# ---------------------------------------------------------------------------
# Dev entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
