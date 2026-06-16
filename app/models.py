from pydantic import BaseModel
from typing import Dict, Any


class Payload(BaseModel):
    value: float
    unit: str


class TelemetryData(BaseModel):
    device_id: str
    timestamp: str
    payload: Payload
    signature: str