FROM apache/airflow:2.10.5

USER airflow

RUN pip install --no-cache-dir \
    databricks-sql-connector \
    databricks-sdk \
    "protobuf==4.25.8"
