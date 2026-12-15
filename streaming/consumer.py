import json
import os
from kafka import KafkaConsumer

KAFKA_SERVER = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

consumer = KafkaConsumer(
    "insurance_claims",
    bootstrap_servers=KAFKA_SERVER,
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="insureiq360-consumer-group",
    value_deserializer=lambda value: json.loads(value.decode("utf-8"))
)

print("Listening for insurance claim events...\n")
print("Kafka server:", KAFKA_SERVER)

try:
    for message in consumer:
        claim = message.value

        print("Received claim event")
        print("Claim ID:", claim["claim_id"])
        print("Claim Type:", claim["claim_type"])
        print("Claim Amount:", claim["claimed_amount"])
        print("Status:", claim["status"])
        print("-" * 50)

except KeyboardInterrupt:
    print("Consumer stopped.")

finally:
    consumer.close()
