import sys
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import IsolationForest

from backend.databricks_reader import get_connection

SOURCE_TABLE = "workspace.silver.silver_claim_ml_features"
TARGET_TABLE = "workspace.gold.gold_claim_anomaly_predictions"
MODEL_PATH = PROJECT_ROOT / "ml" / "isolation_forest_model.pkl"
BATCH_SIZE = 200


def load_claim_data():
    connection = get_connection()
    try:
        query = f"""
            SELECT claim_id, claimed_amount, claim_type,
                   incident_year, incident_month, incident_day_of_week
            FROM {SOURCE_TABLE}
        """
        return pd.read_sql(query, connection)
    finally:
        connection.close()


def train_anomaly_model(df):
    numerical_features = [
        "claimed_amount", "incident_year",
        "incident_month", "incident_day_of_week"
    ]
    categorical_features = ["claim_type"]

    preprocessor = ColumnTransformer([
        ("numeric", StandardScaler(), numerical_features),
        ("category", OneHotEncoder(handle_unknown="ignore"), categorical_features)
    ])

    model = Pipeline([
        ("preprocessor", preprocessor),
        ("isolation_forest", IsolationForest(
            n_estimators=100,
            contamination=0.05,
            random_state=42
        ))
    ])

    features = numerical_features + categorical_features
    model.fit(df[features])

    predictions = model.predict(df[features])
    scores = model.decision_function(df[features])

    results = df[["claim_id", "claimed_amount", "claim_type"]].copy()
    results["anomaly_prediction"] = predictions
    results["anomaly_score"] = scores
    results["risk_status"] = results["anomaly_prediction"].map({
        1: "Normal",
        -1: "Anomaly"
    })
    results["model_run_timestamp"] = datetime.now(timezone.utc).replace(tzinfo=None)

    return model, results


def sql_string(value):
    return "'" + str(value).replace("'", "''") + "'"


def sql_number(value):
    return str(float(value))


def save_predictions(results):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(f"""
            CREATE OR REPLACE TABLE {TARGET_TABLE} (
                claim_id BIGINT,
                claimed_amount DOUBLE,
                claim_type STRING,
                anomaly_prediction INT,
                anomaly_score DOUBLE,
                risk_status STRING,
                model_run_timestamp TIMESTAMP
            )
        """)

        rows = list(results.itertuples(index=False, name=None))
        total = len(rows)

        for start in range(0, total, BATCH_SIZE):
            batch = rows[start:start + BATCH_SIZE]
            values = []

            for row in batch:
                claim_id, amount, claim_type, prediction, score, status, run_time = row

                timestamp = pd.Timestamp(run_time).strftime("%Y-%m-%d %H:%M:%S")

                values.append(
                    f"({int(claim_id)}, "
                    f"{sql_number(amount)}, "
                    f"{sql_string(claim_type)}, "
                    f"{int(prediction)}, "
                    f"{sql_number(score)}, "
                    f"{sql_string(status)}, "
                    f"TIMESTAMP '{timestamp}')"
                )

            insert_query = f"""
                INSERT INTO {TARGET_TABLE}
                (claim_id, claimed_amount, claim_type,
                 anomaly_prediction, anomaly_score,
                 risk_status, model_run_timestamp)
                VALUES {", ".join(values)}
            """

            cursor.execute(insert_query)
            print(f"Inserted {min(start + len(batch), total)} / {total} predictions")

        print(f"All {total} predictions saved successfully.")

    finally:
        cursor.close()
        connection.close()


def main():
    print("Loading claims from Databricks...")
    df = load_claim_data()
    print(f"Loaded records: {len(df)}")

    if df.empty:
        raise ValueError("No claims available for training.")

    print("Training Isolation Forest...")
    model, results = train_anomaly_model(df)

    joblib.dump(model, MODEL_PATH)
    print(f"Model saved: {MODEL_PATH}")

    print("Saving predictions to Databricks Gold...")
    save_predictions(results)

    print("\nML processing completed!")
    print(f"Total claims: {len(results)}")
    print(f"Normal claims: {(results['risk_status'] == 'Normal').sum()}")
    print(f"Anomalies detected: {(results['risk_status'] == 'Anomaly').sum()}")


if __name__ == "__main__":
    main()
