import os
import sqlite3
from datetime import datetime, timezone
import paho.mqtt.client as mqtt

MQTT_BROKER = "mosquitto"
MQTT_PORT = 1883
MQTT_TOPIC = "buildings/#"
DB_PATH = "/app/data/telemetry.db"

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            topic TEXT NOT NULL,
            payload TEXT NOT NULL,
            severity TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def classify_alert(topic: str, payload: str) -> str:
    msg = f"{topic} {payload}".lower()
    if "wet" in msg or "smoke" in msg or "co_alarm" in msg:
        return "CRITICAL"
    if "temp" in msg:
        try:
            temp_val = float(payload)
            if temp_val <= 4.0:
                return "WARNING_FREEZE"
        except ValueError:
            pass
    return "INFO"

def on_connect(client, userdata, flags, reason_code, properties=None):
    print(f"[CONNECTED] Subscribed to {MQTT_TOPIC}")
    client.subscribe(MQTT_TOPIC)

def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode("utf-8", errors="replace").strip()
    timestamp = datetime.now(timezone.utc).isoformat()
    severity = classify_alert(topic, payload)

    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO events (timestamp, topic, payload, severity) VALUES (?, ?, ?, ?)",
        (timestamp, topic, payload, severity),
    )
    conn.commit()
    conn.close()

    print(f"[{severity}] {timestamp} | {topic} -> {payload}")
    if severity != "INFO":
        print(f"  >>> DISPATCH ALERT: Immediate maintenance action triggered for {topic}!")

if __name__ == "__main__":
    init_db()
    print(f"[STARTUP] SQLite database initialized at {DB_PATH}")
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_forever()