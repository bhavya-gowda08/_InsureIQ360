import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.databricks_reader import get_connection
from streaming.bronze_to_silver_gold import (
    process_new_claims,
    refresh_gold,
    refresh_risk_summary
)


def main():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        print("Starting Airflow Bronze-to-Gold transformation...")

        process_new_claims(cursor)
        print("Silver processing completed.")

        refresh_gold(cursor)
        print("Gold claim metrics refreshed.")

        refresh_risk_summary(cursor)
        print("Gold risk summary refreshed.")

        print("Airflow transformation completed successfully.")

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
