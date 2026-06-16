import time
import random
import base64
import requests
from datetime import datetime, timezone
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from app.crypto_utils import create_message_for_signing


API_URL = "http://127.0.0.1:8000/api/v1/telemetry"

SENSORS = [
    {
        "device_id": "temp-001",
        "unit": "C",
        "min": 20,
        "max": 35
    },
    {
        "device_id": "humidity-001",
        "unit": "%",
        "min": 30,
        "max": 80
    },
    {
        "device_id": "pressure-001",
        "unit": "kPa",
        "min": 90,
        "max": 110
    }
]


def load_private_key(device_id: str):
    private_key_path = Path("keys") / f"{device_id}_private.pem"
    return serialization.load_pem_private_key(
        private_key_path.read_bytes(),
        password=None
    )


def sign_data(device_id: str, timestamp: str, payload: dict) -> str:
    private_key = load_private_key(device_id)

    message = create_message_for_signing(
        device_id=device_id,
        timestamp=timestamp,
        payload=payload
    )

    signature = private_key.sign(
        message,
        padding.PKCS1v15(),
        hashes.SHA256()
    )

    return base64.b64encode(signature).decode()


def generate_sensor_data(sensor: dict) -> dict:
    value = round(random.uniform(sensor["min"], sensor["max"]), 2)

    payload = {
        "value": value,
        "unit": sensor["unit"]
    }

    timestamp = datetime.now(timezone.utc).isoformat()

    signature = sign_data(
        device_id=sensor["device_id"],
        timestamp=timestamp,
        payload=payload
    )

    return {
        "device_id": sensor["device_id"],
        "timestamp": timestamp,
        "payload": payload,
        "signature": signature
    }


def main():
    while True:
        for sensor in SENSORS:
            data = generate_sensor_data(sensor)

            try:
                response = requests.post(API_URL, json=data)
                print(data["device_id"], response.status_code, response.json()["message"])
            except Exception as e:
                print("Error sending data:", e)

        print("---")
        time.sleep(5)


if __name__ == "__main__":
    main()