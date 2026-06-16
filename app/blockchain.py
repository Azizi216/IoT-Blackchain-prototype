import hashlib
import json
from datetime import datetime
from pathlib import Path


class Blockchain:
    def __init__(self, difficulty: int = 3, storage_file: str = "data/blockchain.json"):
        self.chain = []
        self.difficulty = difficulty
        self.storage_file = Path(storage_file)

        if self.storage_file.exists():
            self.load_from_file()
        else:
            self.create_genesis_block()
            self.save_to_file()

    def save_to_file(self):
        self.storage_file.parent.mkdir(exist_ok=True)

        data = {
            "difficulty": self.difficulty,
            "chain": self.chain
        }

        self.storage_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load_from_file(self):
        data = json.loads(self.storage_file.read_text(encoding="utf-8"))
        self.difficulty = data["difficulty"]
        self.chain = data["chain"]

    def create_genesis_block(self):
        genesis_block = {
            "index": 0,
            "timestamp": datetime.utcnow().isoformat(),
            "transactions": [],
            "previous_hash": "0",
            "nonce": 0,
            "hash": ""
        }

        genesis_block["hash"] = self.calculate_hash(genesis_block)
        self.chain.append(genesis_block)

    def calculate_hash(self, block: dict) -> str:
        block_copy = block.copy()
        block_copy.pop("hash", None)

        block_text = json.dumps(block_copy, sort_keys=True)
        return hashlib.sha256(block_text.encode()).hexdigest()

    def mine_block(self, transactions: list) -> dict:
        block = {
            "index": len(self.chain),
            "timestamp": datetime.utcnow().isoformat(),
            "transactions": transactions,
            "previous_hash": self.chain[-1]["hash"],
            "nonce": 0,
            "hash": ""
        }

        target = "0" * self.difficulty

        while True:
            block["hash"] = self.calculate_hash(block)

            if block["hash"].startswith(target):
                break

            block["nonce"] += 1

        self.chain.append(block)
        self.save_to_file()
        return block

def add_transaction(self, transaction: dict) -> dict:
    if not self.is_chain_valid():
        raise ValueError("Cannot add transaction because blockchain is invalid")

    new_block = self.mine_block([transaction])

    if not self.is_chain_valid():
        raise ValueError("Blockchain became invalid after adding block")

    return new_block

    def is_chain_valid(self) -> bool:
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            if current_block["previous_hash"] != previous_block["hash"]:
                return False

            if current_block["hash"] != self.calculate_hash(current_block):
                return False

            if not current_block["hash"].startswith("0" * self.difficulty):
                return False

        return True

    def get_device_history(self, device_id: str) -> list:
        history = []

        for block in self.chain:
            for transaction in block["transactions"]:
                if transaction["device_id"] == device_id:
                    history.append(transaction)

        return history