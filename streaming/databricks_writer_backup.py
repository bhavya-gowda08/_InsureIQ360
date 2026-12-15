import os
import json
from kafka import KafkaConsumer
from databricks import sql

KAFKA_TOPIC = "insurance_claims"
TABLE_NAME = "workspace.bronze.bronze_kafka_claim_events"

# Connect to Databricks using OAuth
connection = sql.connect(
    server_hostname=os.environ["DATABRICKS_SERVER_HOSTNAME"],
    http_path=os.environ["DATABRICKS_HTTP_PATH"],
    auth_type="databricks-oauth"
)

cursor = connection.cursor()

# Create the Bronze Delta table
cursor.execute(f"""
CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
    event_id STRING,
    claim_id BIGINT,
    policy_id BIGINT,
    customer_id BIGINT,
    claim_type STRING,
    claimed_amount DOUBLE,
    status STRING,
    incident_date DATE,
    event_timestamp TIMESTAMP,
    ingestion_timestamp TIMESTAMP
)
USING DELTA
""")

print("Bronze Delta table is ready!")

# Create a new consumer group to read the demo events
consumer = KafkaConsumer(
    KAFKA_TOPIC,
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=False,
    group_id="insureiq360-databricks-writer-v1",
    value_deserializer=lambda value: json.loads(value.decode("utf-8")),
    consumer_timeout_ms=60000
)

merge_sql = f"""
MERGE INTO {TABLE_NAME} AS target
USING (
    SELECT
        CAST(? AS STRING) AS event_id,
        CAST(? AS BIGINT) AS claim_id,
        CAST(? AS BIGINT) AS policy_id,
        CAST(? AS BIGINT) AS customer_id,
        CAST(? AS STRING) AS claim_type,
        CAST(? AS DOUBLE) AS claimed_amount,
        CAST(? AS STRING) AS status,
        CAST(? AS DATE) AS incident_date,
        CAST(? AS TIMESTAMP) AS event_timestamp
) AS source
ON target.event_id = source.event_id

WHEN NOT MATCHED THEN INSERT (
    event_id, claim_id, policy_id, customer_id,
    claim_type, claimed_amount, status,
    incident_date, event_timestamp, ingestion_timestamp
)
VALUES (
    source.event_id, source.claim_id, source.policy_id,
    source.customer_id, source.claim_type,
    source.claimed_amount, source.status,
    source.incident_date, source.event_timestamp,
    CURRENT_TIMESTAMP()
)
"""

processed = 0

try:
    print("Reading Kafka events and writing to Databricks...")

    for message in consumer:
        claim = message.value

        cursor.execute(
            merge_sql,
            (
                claim["event_id"],
                claim["claim_id"],
                claim["policy_id"],
                claim["customer_id"],
                claim["claim_type"],
                claim["claimed_amount"],
                claim["status"],
                claim["incident_date"],
                claim["event_timestamp"]
            )
        )

        processed += 1
        print(f"Stored claim {claim['claim_id']} in Databricks")

        # Commit Kafka offset only after successful database write
        consumer.commit()

    print(f"\nFinished! Processed {processed} events.")

except Exception as error:
    print("Streaming error:", error)

finally:
    consumer.close()
    cursor.close()
    connection.close()
