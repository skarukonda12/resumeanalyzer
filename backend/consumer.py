from kafka import KafkaConsumer

consumer=KafkaConsumer(
    "resume_analysis_events",
    bootstrap_servers="localhost:9092",
    value_deserializer=lambda m: json.loads(m.decode("utf-8"))
)

print("Waiting for messages...")

for message in consumer:
    print(message.value)

