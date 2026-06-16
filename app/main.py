from fastapi import FastAPI, HTTPException

from app.blockchain import Blockchain
from app.models import TelemetryData
from app.crypto_utils import verify_signature


app = FastAPI(
    title="IoT Blockchain Prototype",
    description="Secure telemetry storage using blockchain and digital signatures",
    version="1.0.0"
)

blockchain = Blockchain(difficulty=3)


def model_to_dict(model):
    if hasattr(model, "model_dump"):
        return model.model_dump()
    return model.dict()


@app.get("/")
def root():
    return {
        "message": "IoT Blockchain API is running",
        "docs": "/docs"
    }


@app.post("/api/v1/telemetry")
def receive_telemetry(data: TelemetryData):
    payload_dict = model_to_dict(data.payload)

    is_valid_signature = verify_signature(
        device_id=data.device_id,
        timestamp=data.timestamp,
        payload=payload_dict,
        signature=data.signature
    )

    if not is_valid_signature:
        raise HTTPException(
            status_code=400,
            detail="Invalid device signature. Telemetry rejected."
        )

    transaction = {
        "device_id": data.device_id,
        "timestamp": data.timestamp,
        "payload": payload_dict,
        "signature": data.signature
    }

    try:
        new_block = blockchain.add_transaction(transaction)
    except ValueError as e:
        raise HTTPException(
            status_code=409,
            detail=str(e)
        )

    return {
        "message": "Telemetry accepted and stored in blockchain",
        "block": new_block
    }


@app.get("/api/v1/chain")
def get_chain():
    return {
        "length": len(blockchain.chain),
        "chain": blockchain.chain
    }


@app.get("/api/v1/validate")
def validate_chain():
    is_valid = blockchain.is_chain_valid()

    return {
        "valid": is_valid,
        "message": "Blockchain is valid" if is_valid else "Blockchain is invalid"
    }


@app.get("/api/v1/device/{device_id}")
def get_device_history(device_id: str):
    history = blockchain.get_device_history(device_id)

    return {
        "device_id": device_id,
        "count": len(history),
        "history": history
    }


@app.post("/api/v1/tamper")
def tamper_block():
    if len(blockchain.chain) < 2:
        raise HTTPException(
            status_code=400,
            detail="Need at least one real block to tamper with"
        )

    if len(blockchain.chain[1]["transactions"]) == 0:
        raise HTTPException(
            status_code=400,
            detail="Block 1 has no transactions to tamper with"
        )

    blockchain.chain[1]["transactions"][0]["payload"]["value"] = 999999

    return {
        "message": "Block 1 was tampered for demo",
        "block": blockchain.chain[1],
        "valid_after_tamper": blockchain.is_chain_valid()
    }