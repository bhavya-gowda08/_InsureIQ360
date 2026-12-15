from datetime import datetime
from airflow import DAG
from airflow.operators.python import PythonOperator

from backend.databricks_reader import get_connection
from streaming.airflow_transform import main as run_transformation

def validate_silver_data():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                COUNT(*) AS total_rows,
                COUNT(DISTINCT event_id) AS unique_events,
                SUM(CASE WHEN claim_id IS NULL THEN 1 ELSE 0 END) AS null_claims,
                SUM(CASE WHEN claimed_amount <= 0 THEN 1 ELSE 0 END) AS invalid_amounts
            FROM workspace.silver.silver_kafka_claim_events
        """)

        row = cursor.fetchone()

        total_rows, unique_events, null_claims, invalid_amounts = row

        print("Silver rows:", total_rows)
        print("Unique events:", unique_events)
        print("Null claim IDs:", null_claims)
        print("Invalid amounts:", invalid_amounts)

        if total_rows == 0:
            raise ValueError("Silver table is empty.")

        if total_rows != unique_events:
            raise ValueError("Duplicate event IDs found.")

        if null_claims > 0 or invalid_amounts > 0:
            raise ValueError("Silver data-quality validation failed.")

        print("Silver data-quality validation passed.")

    finally:
        cursor.close()
        connection.close()

def validate_gold_data():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM workspace.gold.gold_kafka_claim_metrics
        """)

        metrics_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM workspace.gold.gold_claim_risk_summary
        """)

        risk_count = cursor.fetchone()[0]

        print("Gold claim metric groups:", metrics_count)
        print("Gold risk categories:", risk_count)

        if metrics_count == 0 or risk_count == 0:
            raise ValueError("Gold summary tables are empty.")

        print("Gold validation passed.")

    finally:
        cursor.close()
        connection.close()

with DAG(
    dag_id="insureiq360_databricks_pipeline",
    description="Automate Bronze, Silver, Gold transformations and data quality",
    start_date=datetime(2026, 12, 15),
    schedule_interval="@daily",
    catchup=False,
    default_args={
        "owner": "insureiq360",
        "retries": 1,
    },
    tags=["InsureIQ360", "Databricks", "DataEngineering"],
) as dag:

    transform_data = PythonOperator(
        task_id="bronze_to_silver_gold_transformation",
        python_callable=run_transformation,
    )

    silver_quality = PythonOperator(
        task_id="silver_data_quality_check",
        python_callable=validate_silver_data,
    )

    gold_quality = PythonOperator(
        task_id="gold_summary_validation",
        python_callable=validate_gold_data,
    )

    transform_data >> silver_quality >> gold_quality
