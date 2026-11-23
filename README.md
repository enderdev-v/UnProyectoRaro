# Predictor de meta competitivo de Pokemon

Proyecto ejecutable para Windows + Visual Studio Code. La aplicación entrena un clasificador al iniciar usando `PokemonData.csv`.

## 1. Ejecutar localmente (CMD de VS Code)

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m pytest -v
python -m uvicorn app.main:app --reload
```

Abrir `http://127.0.0.1:8000/`, `/docs` y `/health`.
Las métricas Prometheus están disponibles en `http://127.0.0.1:8000/metrics`.

## 2. Probar Docker (si se incluye un Dockerfile)

```bat
docker build -t telco-api:v1 .
docker run --rm -p 8000:8000 --name telco-api telco-api:v1
```

Abrir `http://127.0.0.1:8000/docs`. Detener con Ctrl+C.

## 3. Publicar en GitHub

Crear un repositorio vacío para el proyecto. Sustituir `TU_USUARIO` y `NOMBRE_REPOSITORIO`:

```bat
git init -b main
git add .
git commit -m "Proyecto inicial CI CD"
git remote add origin https://github.com/TU_USUARIO/NOMBRE_REPOSITORIO.git
git push -u origin main
```

En **Actions**, observar los jobs `test` y `docker`. La publicación ocurre solo en push a `main` después de pasar las pruebas. En Pull Request se ejecutan pruebas, pero no se publica la imagen.

## MLOps

- Instalar las herramientas con `python -m pip install -r requirements-mlops.txt`.
- Reproducir el entrenamiento con `dvc repro`.
- Ejecutar tracking con `python -m scripts.train`.
- Consultar MLflow con `mlflow ui --backend-store-uri sqlite:///mlflow.db`.
- El DAG de Airflow está en `airflow/dags/pokemon_pipeline.py`.
- Las métricas Prometheus están en `/metrics`.
-
## Ejecutar toda la plataforma

```bat
docker compose up --build
```

Servicios disponibles:

- API y formulario: <http://localhost:8000>
- Airflow: <http://localhost:8080> (usuario: `admin`, contraseña: `admin`)
- MLflow: <http://localhost:5000>
- Prometheus: <http://localhost:9090>
- Grafana: <http://localhost:3000> (usuario: `admin`, contraseña: `admin`)

## DVC

El almacenamiento local predeterminado está configurado en `dvc-storage/`.

```bat
dvc repro
dvc push
dvc pull
```
