import json
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kafka import KafkaConsumer
from backend.databricks_reader import get_connection

KAFKA_TOPIC = "insurance_claims"
KAFKA_SERVER = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)
TABLE_NAME = "workspace.bronze.bronze_kafka_claim_events"


def main():
    connection = get_connection()
    cursor = connection.cursor()

    consumer = None

    try:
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

        consumer = KafkaConsumer(
            KAFKA_TOPIC,
            bootstrap_servers=KAFKA_SERVER,
            auto_offset_reset="earliest",
            enable_auto_commit=False,
            group_id="insureiq360-databricks-writer-v1",
            value_deserializer=lambda value: json.loads(
                value.decode("utf-8")
            )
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

        print("Listening continuously for Kafka events...")
        print("Kafka server:", KAFKA_SERVER)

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

            consumer.commit()

            print(
                f"Stored claim {claim['claim_id']} "
                "in Bronze successfully."
            )

    except KeyboardInterrupt:
        print("\nStopping Kafka consumer...")

    except Exception as error:
        print("Streaming error:", error)
        raise

    finally:
        if consumer is not None:
            consumer.close()

        cursor.close()
        connection.close()
        print("Databricks connection closed.")


if __name__ == "__main__":
    main()
