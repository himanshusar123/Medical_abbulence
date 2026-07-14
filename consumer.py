# consumer.py

from kafka import KafkaConsumer
import sqlite3
import json
import os

# Ensure the database directory exists
os.makedirs("data", exist_ok=True)

consumer = KafkaConsumer(
    "ambulance-events",
    bootstrap_servers='localhost:9092',
    auto_offset_reset='earliest',
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

conn = sqlite3.connect(
    "data/meditrack.db",
    check_same_thread=False
)

cur = conn.cursor()

for msg in consumer:

    data = msg.value

    cur.execute("""
    INSERT INTO ambulance_events
    VALUES (?,?,?,?,?,?,?,?,?,?)
    """, (
        data["event_id"],
        data["ambulance_id"],
        data["driver_name"],
        data["patient_priority"],
        data["pickup_city"],
        data["destination_hospital"],
        data["status"],
        data["distance_km"],
        data["eta_minutes"],
        data["timestamp"]
    ))

    conn.commit()

    print("Stored:", data["event_id"])