import os
from pathlib import Path

from sklearn.metrics import accuracy_score, f1_score

from app.model import DATA_PATH, MODEL_PATH, load_params, prepare_training_data, train_model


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
    params = load_params()
    features, target, cutoff = prepare_training_data(DATA_PATH)
    with mlflow.start_run() as run:
        model, _, training_accuracy = train_model(DATA_PATH, MODEL_PATH)
        predictions = model.predict(features)
        mlflow.log_params({
            "n_estimators": params["n_estimators"],
            "random_state": params["random_state"],
            "classification_quantile": params["classification_quantile"],
        })
        mlflow.log_metrics({
            "accuracy": accuracy_score(target, predictions),
            "f1": f1_score(target, predictions),
            "training_accuracy": training_accuracy,
            "classification_cutoff": cutoff,
        })
        mlflow.log_artifact(str(DATA_PATH))
        model_info = mlflow.sklearn.log_model(
            model,
            name="model",
            skops_trusted_types=["sklearn.tree._tree.Tree"],
        )
        client = mlflow.tracking.MlflowClient()
        try:
            client.create_registered_model("pokemon-meta-champion")
        except mlflow.exceptions.MlflowException:
            pass
        model_version = client.create_model_version(
            name="pokemon-meta-champion",
            source=model_info.model_uri,
            run_id=run.info.run_id,
        )
        client.set_registered_model_alias(
            "pokemon-meta-champion",
            "champion",
            model_version.version,
        )
        print(f"Modelo guardado en {MODEL_PATH}; tracking en {tracking_uri}.")


if __name__ == "__main__":
    main()
