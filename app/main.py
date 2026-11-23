import time

import pandas as pd
import joblib
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from app.schemas import PokemonInput
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from app.model import (
    BASE_DIR,
    DATA_PATH,
    build_model,
    MODEL_PATH,
    prepare_training_data,
)

training_features, training_target, meta_cutoff = prepare_training_data(DATA_PATH)
if MODEL_PATH.is_file():
    model = joblib.load(MODEL_PATH)
else:
    model = build_model()
    model.fit(training_features, training_target)

app = FastAPI(title="Pokemon Meta Predictor API", version="1.0")
PREDICTIONS = Counter("pokemon_predictions_total", "Total de predicciones realizadas", ["prediction"])
PREDICTION_LATENCY = Histogram("pokemon_prediction_latency_seconds", "Latencia de /predict")

@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/metrics")
async def metrics():
    return HTMLResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/", response_class=HTMLResponse)
async def home():
    return (BASE_DIR / "templates" / "index.html").read_text(encoding="utf-8")

@app.post("/predict")
async def predict(pokemon: PokemonInput):
    started_at = time.perf_counter()
    values = pokemon.model_dump()
    frame = pd.DataFrame([{
        "Type1": values["type1"],
        "Type2": values["type2"] or "None",
        "HP": values["hp"],
        "Attack": values["attack"],
        "Defense": values["defense"],
        "SpAtk": values["sp_atk"],
        "SpDef": values["sp_def"],
        "Speed": values["speed"],
        "Generation": values["generation"],
        "Legendary": values["legendary"],
    }])
    prediction = int(model.predict(frame)[0])
    probability = float(model.predict_proba(frame)[0, 1])
    PREDICTIONS.labels(prediction=str(prediction)).inc()
    PREDICTION_LATENCY.observe(time.perf_counter() - started_at)
    return {
        "pokemon": values["name"],
        "prediction": prediction,
        "is_meta": bool(prediction),
        "meta_probability": probability,
        "message": "Probablemente es meta" if prediction else "Probablemente no es meta",
        "classification_cutoff": meta_cutoff,
    }
