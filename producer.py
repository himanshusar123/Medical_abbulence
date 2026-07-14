# producer.py

from kafka import KafkaProducer
from faker import Faker
import json
import random
import uuid
import time
from datetime import datetime

fake = Faker()

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

cities = [
    "Chennai",
    "Mumbai",
    "Delhi",
    "Hyderabad",
    "Bangalore"
]

hospitals = [
    "Apollo",
    "Fortis",
    "AIIMS",
    "Global Hospital",
    "Medanta"
]

statuses = [
    "On Route",
    "Picked Patient",
    "Reached Hospital"
]

priorities = [
    "Critical",
    "High",
    "Medium",
    "Low"
]


while True:

    event = {
        "event_id": str(uuid.uuid4()),
        "ambulance_id": f"AMB{random.randint(100,999)}",
        "driver_name": fake.name(),
        "patient_priority": random.choice(priorities),
        "pickup_city": random.choice(cities),
        "destination_hospital": random.choice(hospitals),
        "status": random.choice(statuses),
        "distance_km": round(random.uniform(1,50),2),
        "eta_minutes": random.randint(5,60),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    producer.send(
        "ambulance-events",
        value=event
    )

    print("Sent:", event)

    time.sleep(2)