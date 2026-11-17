from pathlib import Path
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from app.schemas import PokemonInput

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "PokemonData.csv"
pokemon_data = pd.read_csv(DATA_PATH)

STAT_COLUMNS = ["HP", "Attack", "Defense", "SpAtk", "SpDef", "Speed"]
FEATURE_COLUMNS = ["Type1", "Type2", *STAT_COLUMNS, "Generation", "Legendary"]


def competitive_score(frame: pd.DataFrame) -> pd.Series:
    total_stats = frame[STAT_COLUMNS].sum(axis=1)
    best_offense = frame[["Attack", "SpAtk"]].max(axis=1)
    return total_stats + frame["Speed"] * 0.5 + best_offense * 0.5 + frame["Legendary"].astype(int) * 50


pokemon_data["Type2"] = pokemon_data["Type2"].fillna("None")
pokemon_data["meta_score"] = competitive_score(pokemon_data)
meta_cutoff = float(pokemon_data["meta_score"].quantile(0.75))
pokemon_data["is_meta"] = (pokemon_data["meta_score"] >= meta_cutoff).astype(int)

preprocessor = ColumnTransformer(
    transformers=[
        ("categorical", OneHotEncoder(handle_unknown="ignore"), ["Type1", "Type2"]),
        ("numeric", "passthrough", [*STAT_COLUMNS, "Generation", "Legendary"]),
    ]
)
model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(n_estimators=250, random_state=42, class_weight="balanced")),
    ]
)
model.fit(pokemon_data[FEATURE_COLUMNS], pokemon_data["is_meta"])

app = FastAPI(title="Pokemon Meta Predictor API", version="1.0")

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/", response_class=HTMLResponse)
async def home():
    return (BASE_DIR / "templates" / "index.html").read_text(encoding="utf-8")

@app.post("/predict")
async def predict(pokemon: PokemonInput):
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
    return {
        "pokemon": values["name"],
        "prediction": prediction,
        "is_meta": bool(prediction),
        "meta_probability": probability,
        "message": "Probablemente es meta" if prediction else "Probablemente no es meta",
        "classification_cutoff": meta_cutoff,
    }
