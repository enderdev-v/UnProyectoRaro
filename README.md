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

## Notas

- `PokemonData.csv` contiene las estadísticas base, tipos, generación y condición legendaria.
- Como el CSV no tiene una etiqueta histórica de meta, la aplicación crea una etiqueta proxy para el 25% superior de un puntaje basado en total de estadísticas, velocidad, mejor estadística ofensiva y condición legendaria.
- Variables de entrada: nombre, tipos, HP, ataque, defensa, ataque especial, defensa especial, velocidad, generación y si es legendario.
- El workflow implementa integración continua y publicación de imagen (Continuous Delivery), no despliegue automático a producción.
- Para producción, fijar versiones exactas de dependencias, verificar el artefacto y usar datos/modelos validados.
