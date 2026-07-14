# database.py

import sqlite3
import os


def create_table():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect("data/meditrack.db")

    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS ambulance_events(
        event_id TEXT,
        ambulance_id TEXT,
        driver_name TEXT,
        patient_priority TEXT,
        pickup_city TEXT,
        destination_hospital TEXT,
        status TEXT,
        distance_km REAL,
        eta_minutes INTEGER,
        timestamp TEXT
    )
    """)

    conn.commit()
    conn.close()


create_table()