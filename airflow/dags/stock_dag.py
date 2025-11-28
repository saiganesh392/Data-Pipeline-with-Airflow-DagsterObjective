from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import sys

sys.path.append("/opt/airflow/scripts")

from fetch_stock import fetch_stock_data

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="stock_market_pipeline",
    default_args=default_args,
    description="Fetch stock data from API and store in Postgres",
    schedule_interval="@hourly",
    start_date=datetime(2025, 1, 1),
    catchup=False,
) as dag:

    fetch_and_store_task = PythonOperator(
        task_id="fetch_and_store_stock_data",
        python_callable=fetch_stock_data,
    )
