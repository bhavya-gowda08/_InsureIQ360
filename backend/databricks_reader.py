import os

from dotenv import load_dotenv
from databricks import sql
from databricks.sdk.core import Config, oauth_service_principal

load_dotenv()


def get_connection():
    hostname = os.getenv("DATABRICKS_SERVER_HOSTNAME")
    http_path = os.getenv("DATABRICKS_HTTP_PATH")
    client_id = os.getenv("DATABRICKS_CLIENT_ID")
    client_secret = os.getenv("DATABRICKS_CLIENT_SECRET")

    if not all([hostname, http_path, client_id, client_secret]):
        raise ValueError("Missing Databricks credentials in .env")

    def credential_provider():
        config = Config(
            host=f"https://{hostname}",
            client_id=client_id,
            client_secret=client_secret
        )
        return oauth_service_principal(config)

    return sql.connect(
        server_hostname=hostname,
        http_path=http_path,
        credentials_provider=credential_provider
    )


def get_gold_claim_metrics():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                claim_type,
                status,
                total_claims,
                total_claimed_amount,
                average_claim_amount
            FROM workspace.gold.gold_kafka_claim_metrics
            ORDER BY claim_type, status
        """)

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return [dict(zip(columns, row)) for row in rows]

    finally:
        connection.close()

def get_gold_claim_risk_summary():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                risk_category,
                total_claims,
                total_claimed_amount,
                average_claim_amount
            FROM workspace.gold.risk_summary
            ORDER BY
                CASE risk_category
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Low' THEN 3
                END
        """)

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    finally:
        connection.close()

def get_investigation_cases(priority=None, status=None):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT
                case_id,
                claim_id,
                claimed_amount,
                claim_type,
                anomaly_score,
                case_priority,
                case_status,
                trigger_reason,
                created_at
            FROM workspace.gold.gold_claim_investigation_cases
            WHERE 1 = 1
        """
        params = []

        if priority:
            query += " AND case_priority = ?"
            params.append(priority.upper())

        if status:
            query += " AND case_status = ?"
            params.append(status.upper())

        query += " ORDER BY created_at DESC"

        cursor.execute(query, params)

        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_claim_risk_details(claim_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                claim_id,
                claimed_amount,
                claim_type,
                severity,
                anomaly_prediction,
                anomaly_score,
                anomaly_status,
                repair_count,
                total_repair_estimate,
                total_repair_approved,
                total_repair_exposure_gap,
                repair_review_flag,
                processed_at
            FROM workspace.gold.gold_claim_risk_intelligence
            WHERE claim_id = ?
        """, (claim_id,))

        row = cursor.fetchone()

        if not row:
            return None

        columns = [column[0] for column in cursor.description]
        return dict(zip(columns, row))

    finally:
        connection.close()


def get_claim_notifications(status=None):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT
                notification_id,
                case_id,
                claim_id,
                case_priority,
                notification_channel,
                recipient_role,
                notification_status,
                trigger_reason,
                created_at
            FROM workspace.gold.gold_claim_notifications
            WHERE 1 = 1
        """
        params = []

        if status:
            query += " AND notification_status = ?"
            params.append(status.upper())

        query += " ORDER BY created_at DESC"

        cursor.execute(query, params)

        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_sla_reviews():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                ticket_id,
                customer_id,
                claim_id,
                issue_type,
                created_at,
                as_of_timestamp,
                ticket_age_hours,
                sla_status
            FROM workspace.gold.gold_sla_review
            ORDER BY ticket_age_hours DESC
        """)

        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    finally:
        connection.close()

