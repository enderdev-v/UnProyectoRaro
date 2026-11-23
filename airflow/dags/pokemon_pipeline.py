from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator


with DAG(
    dag_id="pokemon_meta_training",
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["mlops", "pokemon"],
) as dag:
    train_and_track = BashOperator(
        task_id="train_and_track_model",
        bash_command="cd {{ var.value.pokemon_project_dir | default('/opt/pokemon') }} && dvc repro && dvc push",
    )
