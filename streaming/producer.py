import json
import time
import random
import os
import uuid
from datetime import datetime
from kafka import KafkaProducer

KAFKA_SERVER = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

producer = KafkaProducer(
    bootstrap_servers=KAFKA_SERVER,
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),
    key_serializer=lambda key: str(key).encode("utf-8")
)

claim_types = ["Accident", "Medical", "Theft", "Damage"]
statuses = ["Pending", "Under Review"]

try:
    for i in range(5):
        claim_id = 30001 + i
        event_id = f"CLAIM-{claim_id}-{uuid.uuid4().hex[:8]}"

        claim_event = {
            "event_id": event_id,
            "claim_id": claim_id,
            "policy_id": random.randint(5001, 6000),
            "customer_id": random.randint(1001, 2000),
            "claim_type": random.choice(claim_types),
            "claimed_amount": round(random.uniform(10000, 500000), 2),
            "status": random.choice(statuses),
            "incident_date": datetime.now().strftime("%Y-%m-%d"),
            "event_timestamp": datetime.now().isoformat()
        }

        producer.send("insurance_claims", key=claim_id, value=claim_event)
        print("Sent claim event:", claim_event)
        time.sleep(2)

    producer.flush()
    print("\nAll claim events sent successfully!")

except Exception as e:
    print("Producer error:", e)

finally:
    producer.close()
