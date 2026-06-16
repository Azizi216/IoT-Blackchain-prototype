import base64
import json
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding


def create_message_for_signing(device_id: str, timestamp: str, payload: dict) -> bytes:
    data = {
        "device_id": device_id,
        "timestamp": timestamp,
        "payload": payload
    }

    return json.dumps(data, sort_keys=True).encode()


def verify_signature(device_id: str, timestamp: str, payload: dict, signature: str) -> bool:
    public_key_path = Path("keys") / f"{device_id}_public.pem"

    if not public_key_path.exists():
        return False

    public_key = serialization.load_pem_public_key(public_key_path.read_bytes())

    message = create_message_for_signing(device_id, timestamp, payload)

    try:
        public_key.verify(
            base64.b64decode(signature),
            message,
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        return True
    except Exception:
        return False