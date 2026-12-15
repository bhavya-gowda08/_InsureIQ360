import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.databricks_reader import get_connection

BRONZE = "workspace.bronze.bronze_kafka_claim_events"
SILVER = "workspace.silver.silver_kafka_claim_events"
GOLD = "workspace.gold.gold_kafka_claim_metrics"
RISK_GOLD = "workspace.gold.gold_claim_risk_summary"

POLL_INTERVAL = 30


def process_new_claims(cursor):
    cursor.execute(f"""
        MERGE INTO {SILVER} AS target
        USING (
            SELECT
                event_id,
                claim_id,
                policy_id,
                customer_id,
                claim_type,
                claimed_amount,
                status,
                incident_date,
                event_timestamp,
                ingestion_timestamp
            FROM (
                SELECT *,
                    ROW_NUMBER() OVER (
                        PARTITION BY event_id
                        ORDER BY ingestion_timestamp DESC
                    ) AS row_num
                FROM {BRONZE}
                WHERE event_id IS NOT NULL
                  AND claim_id IS NOT NULL
                  AND claim_type IS NOT NULL
                  AND claimed_amount > 0
                  AND status IS NOT NULL
            )
            WHERE row_num = 1
        ) AS source
        ON target.event_id = source.event_id

        WHEN NOT MATCHED THEN INSERT (
            event_id,
            claim_id,
            policy_id,
            customer_id,
            claim_type,
            claimed_amount,
            status,
            incident_date,
            event_timestamp,
            ingestion_timestamp,
            processed_timestamp
        )
        VALUES (
            source.event_id,
            source.claim_id,
            source.policy_id,
            source.customer_id,
            source.claim_type,
            source.claimed_amount,
            source.status,
            source.incident_date,
            source.event_timestamp,
            source.ingestion_timestamp,
            CURRENT_TIMESTAMP()
        )
    """)


def refresh_gold(cursor):
    cursor.execute(f"""
        MERGE INTO {GOLD} AS target
        USING (
            SELECT
                claim_type,
                status,
                COUNT(*) AS total_claims,
                SUM(claimed_amount) AS total_claimed_amount,
                AVG(claimed_amount) AS average_claim_amount
            FROM {SILVER}
            GROUP BY claim_type, status
        ) AS source
        ON target.claim_type = source.claim_type
           AND target.status = source.status

        WHEN MATCHED THEN UPDATE SET
            target.total_claims = source.total_claims,
            target.total_claimed_amount = source.total_claimed_amount,
            target.average_claim_amount = source.average_claim_amount,
            target.updated_at = CURRENT_TIMESTAMP()

        WHEN NOT MATCHED THEN INSERT (
            claim_type,
            status,
            total_claims,
            total_claimed_amount,
            average_claim_amount,
            updated_at
        )
        VALUES (
            source.claim_type,
            source.status,
            source.total_claims,
            source.total_claimed_amount,
            source.average_claim_amount,
            CURRENT_TIMESTAMP()
        )
    """)


def refresh_risk_summary(cursor):
    cursor.execute(f"""
        MERGE INTO {RISK_GOLD} AS target
        USING (
            SELECT
                CASE
                    WHEN claimed_amount < 100000 THEN 'Low'
                    WHEN claimed_amount <= 300000 THEN 'Medium'
                    ELSE 'High'
                END AS risk_category,
                COUNT(*) AS total_claims,
                SUM(claimed_amount) AS total_claimed_amount,
                AVG(claimed_amount) AS average_claim_amount
            FROM {SILVER}
            GROUP BY
                CASE
                    WHEN claimed_amount < 100000 THEN 'Low'
                    WHEN claimed_amount <= 300000 THEN 'Medium'
                    ELSE 'High'
                END
        ) AS source
        ON target.risk_category = source.risk_category

        WHEN MATCHED THEN UPDATE SET
            target.total_claims = source.total_claims,
            target.total_claimed_amount = source.total_claimed_amount,
            target.average_claim_amount = source.average_claim_amount

        WHEN NOT MATCHED THEN INSERT (
            risk_category,
            total_claims,
            total_claimed_amount,
            average_claim_amount
        )
        VALUES (
            source.risk_category,
            source.total_claims,
            source.total_claimed_amount,
            source.average_claim_amount
        )
    """)


def main():
    print("Starting Bronze-to-Silver-to-Gold processor...")

    while True:
        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            process_new_claims(cursor)
            print("Silver processing completed.")

            refresh_gold(cursor)
            print("Gold claim metrics refreshed successfully.")

            refresh_risk_summary(cursor)
            print("Gold risk summary refreshed successfully.")

        except Exception as error:
            print("Processing error:", error)

        finally:
            if cursor is not None:
                cursor.close()

            if connection is not None:
                connection.close()

        print(f"Waiting {POLL_INTERVAL} seconds for new records...")
        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSilver, Gold and Risk processor stopped.")
