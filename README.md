# IoT Blockchain Prototype

This project is a simplified blockchain system for secure IoT telemetry storage.

It receives data from simulated IoT devices, verifies the device signature, stores valid data inside blockchain blocks, and provides API endpoints to view and validate the chain.

## Features

* Simulates 3 IoT sensors:

  * Temperature sensor
  * Humidity sensor
  * Pressure sensor
* Uses RSA digital signatures for device authentication.
* Uses SHA-256 hashing for block integrity.
* Uses simple Proof-of-Work mining.
* Detects tampering in old blocks.
* Provides REST API endpoints using FastAPI.
* Saves blockchain data to `data/blockchain.json`.

## Project Structure

```text
iot_blockchain_prototype/
│
├── app/
│   ├── main.py
│   ├── blockchain.py
│   ├── models.py
│   └── crypto_utils.py
│
├── simulator/
│   └── iot_simulator.py
│
├── keys/
├── data/
├── generate_keys.py
├── requirements.txt
└── README.md
```

## Installation

Create and activate virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install packages:

```powershell
pip install -r requirements.txt
```

## Generate Device Keys

```powershell
python generate_keys.py
```

This creates RSA private and public keys for each IoT device inside the `keys/` folder.

## Run the API Server

```powershell
uvicorn app.main:app --reload
```

Open API documentation:

```text
http://127.0.0.1:8000/docs
```

## Run the IoT Simulator

Open a second terminal, activate the virtual environment, then run:

```powershell
python -m simulator.iot_simulator
```

The simulator sends signed telemetry data to the API every few seconds.

## API Endpoints

### POST `/api/v1/telemetry`

Receives IoT telemetry data.

The API verifies the digital signature before storing the data in the blockchain.

### GET `/api/v1/chain`

Returns the full blockchain.

### GET `/api/v1/validate`

Checks whether the blockchain is valid.

Example response:

```json
{
  "valid": true,
  "message": "Blockchain is valid"
}
```

### GET `/api/v1/device/{device_id}`

Returns telemetry history for one device.

Example:

```text
/api/v1/device/temp-001
```

### POST `/api/v1/tamper`

Demo endpoint for testing tampering.

It changes old block data. After this, `/api/v1/validate` should return invalid.

## Invalid Signature Test

Example invalid data:

```powershell
$body = @{
  device_id = "temp-001"
  timestamp = "2026-06-16T12:00:00Z"
  payload = @{
    value = 999
    unit = "C"
  }
  signature = "fake-signature"
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/telemetry" -Method POST -Body $body -ContentType "application/json"
```

Expected result:

```json
{
  "detail": "Invalid device signature. Telemetry rejected."
}
```

## Tampering Test

1. Run the simulator and add some blocks.
2. Check:

```text
http://127.0.0.1:8000/api/v1/validate
```

It should show valid.

3. Call:

```text
POST /api/v1/tamper
```

4. Check validate again:

```text
http://127.0.0.1:8000/api/v1/validate
```

It should show invalid.

## Technologies Used

* Python
* FastAPI
* Uvicorn
* Requests
* Cryptography
* SHA-256
* RSA signatures
* JSON storage
