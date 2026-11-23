from pathlib import Path

import pandas as pd
import yaml
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "PokemonData.csv"
MODEL_PATH = BASE_DIR / "models" / "champion.joblib"
PARAMS_PATH = BASE_DIR / "params.yaml"

STAT_COLUMNS = ["HP", "Attack", "Defense", "SpAtk", "SpDef", "Speed"]
FEATURE_COLUMNS = ["Type1", "Type2", *STAT_COLUMNS, "Generation", "Legendary"]


def competitive_score(frame: pd.DataFrame) -> pd.Series:
    total_stats = frame[STAT_COLUMNS].sum(axis=1)
    best_offense = frame[["Attack", "SpAtk"]].max(axis=1)
    return total_stats + frame["Speed"] * 0.5 + best_offense * 0.5 + frame["Legendary"].astype(int) * 50


def load_params(params_path: Path = PARAMS_PATH) -> dict:
    with params_path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def prepare_training_data(data_path: Path = DATA_PATH) -> tuple[pd.DataFrame, pd.Series, float]:
    data = pd.read_csv(data_path)
    data["Type2"] = data["Type2"].fillna("None")
    data["meta_score"] = competitive_score(data)
    quantile = float(load_params()["classification_quantile"])
    cutoff = float(data["meta_score"].quantile(quantile))
    data["is_meta"] = (data["meta_score"] >= cutoff).astype(int)
    return data[FEATURE_COLUMNS], data["is_meta"], cutoff


def build_model() -> Pipeline:
    params = load_params()
    preprocessor = ColumnTransformer(
        transformers=[
            ("categorical", OneHotEncoder(handle_unknown="ignore"), ["Type1", "Type2"]),
            ("numeric", "passthrough", [*STAT_COLUMNS, "Generation", "Legendary"]),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", RandomForestClassifier(
                n_estimators=int(params["n_estimators"]),
                random_state=int(params["random_state"]),
                class_weight="balanced",
            )),
        ]
    )


def train_model(
    data_path: Path = DATA_PATH,
    model_path: Path = MODEL_PATH,
) -> tuple[Pipeline, float, float]:
    features, target, cutoff = prepare_training_data(data_path)
    trained_model = build_model()
    trained_model.fit(features, target)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    import joblib

    joblib.dump(trained_model, model_path)
    return trained_model, cutoff, float(trained_model.score(features, target))
