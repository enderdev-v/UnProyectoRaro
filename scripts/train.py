import os
from pathlib import Path

from sklearn.metrics import accuracy_score, f1_score

from app.model import DATA_PATH, MODEL_PATH, prepare_training_data, train_model


def main() -> None:
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
    try:
        import mlflow
        import mlflow.sklearn
    except ImportError as error:
        raise RuntimeError(
            "MLflow no está instalado. Instala requirements-mlops.txt para ejecutar el entrenamiento."
        ) from error

    mlflow.set_tracking_uri(tracking_uri)
    features, target, cutoff = prepare_training_data(DATA_PATH)
    with mlflow.start_run():
        model, _, training_accuracy = train_model(DATA_PATH, MODEL_PATH)
        predictions = model.predict(features)
        mlflow.log_params({
            "n_estimators": 250,
            "random_state": 42,
            "classification_quantile": 0.75,
        })
        mlflow.log_metrics({
            "accuracy": accuracy_score(target, predictions),
            "f1": f1_score(target, predictions),
            "training_accuracy": training_accuracy,
            "classification_cutoff": cutoff,
        })
        mlflow.log_artifact(str(DATA_PATH))
        mlflow.sklearn.log_model(
            model,
            "model",
            skops_trusted_types=["sklearn.tree._tree.Tree"],
        )
        print(f"Modelo guardado en {MODEL_PATH}; tracking en {tracking_uri}.")


if __name__ == "__main__":
    main()
