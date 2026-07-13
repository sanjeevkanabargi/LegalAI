"""
Example Airflow DAG for LegalAI
This is a placeholder DAG that demonstrates the workflow structure.
"""

from datetime import datetime, timedelta

from airflow.operators.python import PythonOperator

from airflow import DAG

default_args = {
    'owner': 'legalai',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'legalai_example',
    default_args=default_args,
    description='Example LegalAI DAG',
    schedule_interval=timedelta(hours=1),
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['legalai'],
) as dag:

    def print_hello():
        """Example task."""
        return "Hello from LegalAI Airflow!"

    example_task = PythonOperator(
        task_id='example_task',
        python_callable=print_hello,
    )
