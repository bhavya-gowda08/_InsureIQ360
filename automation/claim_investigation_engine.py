from backend.databricks_reader import get_connection


def create_investigation_cases():
    print("Starting Insurance Claims Automation Engine...")

    merge_sql = """
    MERGE INTO workspace.gold.gold_claim_investigation_cases AS target
    USING (
        SELECT
            CONCAT('CASE-', CAST(claim_id AS STRING)) AS case_id,
            claim_id,
            claimed_amount,
            claim_type,
            anomaly_score,
            investigation_priority AS case_priority,
            'OPEN' AS case_status,
            CASE
                WHEN anomaly_prediction = -1 AND repair_review_flag = 1
                    THEN 'Anomaly detected and repair data requires review'
                WHEN anomaly_prediction = -1
                    THEN 'Unusual claim pattern detected by Isolation Forest'
                WHEN repair_review_flag = 1
                    THEN 'Repair approval exceeds estimated amount'
            END AS trigger_reason,
            CURRENT_TIMESTAMP() AS created_at
        FROM workspace.gold.gold_claim_investigation_priority
        WHERE investigation_priority != 'NORMAL'
    ) AS source
    ON target.claim_id = source.claim_id

    WHEN MATCHED THEN UPDATE SET
        target.case_priority = source.case_priority,
        target.trigger_reason = source.trigger_reason,
        target.anomaly_score = source.anomaly_score,
        target.claimed_amount = source.claimed_amount,
        target.claim_type = source.claim_type

    WHEN NOT MATCHED THEN
    INSERT (
        case_id,
        claim_id,
        claimed_amount,
        claim_type,
        anomaly_score,
        case_priority,
        case_status,
        trigger_reason,
        created_at
    )
    VALUES (
        source.case_id,
        source.claim_id,
        source.claimed_amount,
        source.claim_type,
        source.anomaly_score,
        source.case_priority,
        source.case_status,
        source.trigger_reason,
        source.created_at
    )
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        print("Reading investigation priorities...")
        cursor.execute(merge_sql)

        print("Investigation automation completed.")

        cursor.execute("""
            SELECT case_priority, COUNT(*)
            FROM workspace.gold.gold_claim_investigation_cases
            GROUP BY case_priority
        """)

        for row in cursor.fetchall():
            print(row)

        cursor.close()

    finally:
        connection.close()


if __name__ == "__main__":
    create_investigation_cases()
