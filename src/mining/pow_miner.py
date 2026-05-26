"""
Tencent Agent — PoW NFT Nonce Miner
Brute-force nonce mining on EVM chains for NFT proof-of-work contracts.
"""

import hashlib
import json
import os
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class MiningConfig:
    """Mining configuration for a target NFT contract."""
    contract_address: str
    chain_rpc: str
    chain_id: int
    difficulty_target: int  # leading zeros required
    max_gas_price_gwei: float = 50.0
    batch_size: int = 100_000
    report_interval: int = 10_000


@dataclass
class MiningResult:
    """Result of a mining attempt."""
    found: bool
    nonce: Optional[int] = None
    hash: Optional[str] = None
    attempts: int = 0
    elapsed_seconds: float = 0.0


class PoWMiner:
    """
    Automated PoW nonce miner for EVM NFT contracts.
    
    Mines by brute-forcing nonce values and checking if the resulting
    hash meets the contract's difficulty target.
    """

    def __init__(self, private_key: str, config: MiningConfig):
        self.private_key = private_key
        self.config = config
        self.running = False
        self.total_attempts = 0
        self.start_time = None

    def _get_block_number(self) -> int:
        """Fetch current block number from RPC."""
        payload = json.dumps({
            "jsonrpc": "2.0",
            "method": "eth_blockNumber",
            "params": [],
            "id": 1
        }).encode()
        req = urllib.request.Request(
            self.config.chain_rpc,
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode())
        return int(data["result"], 16)

    def _check_nonce(self, nonce: int, block_number: int, challenge: bytes) -> tuple[bool, str]:
        """Check if nonce produces a hash meeting difficulty target."""
        nonce_bytes = nonce.to_bytes(32, byteorder="big")
        data = challenge + nonce_bytes
        hash_result = hashlib.sha256(data).hexdigest()
        leading_zeros = len(hash_result) - len(hash_result.lstrip("0"))
        return leading_zeros >= self.config.difficulty_target, hash_result

    def mine_batch(self, start_nonce: int, challenge: bytes, block_number: int) -> MiningResult:
        """Mine a batch of nonces and return result."""
        batch_start = time.time()
        
        for i in range(self.config.batch_size):
            nonce = start_nonce + i
            found, hash_val = self._check_nonce(nonce, block_number, challenge)
            self.total_attempts += 1

            if found:
                return MiningResult(
                    found=True,
                    nonce=nonce,
                    hash=hash_val,
                    attempts=i + 1,
                    elapsed_seconds=time.time() - batch_start,
                )

        return MiningResult(
            found=False,
            attempts=self.config.batch_size,
            elapsed_seconds=time.time() - batch_start,
        )

    def run(self, challenge: Optional[bytes] = None):
        """Main mining loop."""
        self.running = True
        self.start_time = time.time()
        nonce = 0

        if challenge is None:
            challenge = os.urandom(32)

        print(f"[Mining] Contract: {self.config.contract_address}")
        print(f"[Mining] Chain ID: {self.config.chain_id}")
        print(f"[Mining] Difficulty: {self.config.difficulty_target} leading zeros")
        print(f"[Mining] Batch size: {self.config.batch_size:,}")

        while self.running:
            block_number = self._get_block_number()
            result = self.mine_batch(nonce, challenge, block_number)

            if result.found:
                elapsed = time.time() - self.start_time
                rate = self.total_attempts / elapsed if elapsed > 0 else 0
                print(f"\n[FOUND] Nonce: {result.nonce}")
                print(f"[FOUND] Hash: {result.hash}")
                print(f"[FOUND] Attempts: {self.total_attempts:,}")
                print(f"[FOUND] Rate: {rate:,.0f} hash/s")
                return result

            nonce += self.config.batch_size

            if self.total_attempts % self.config.report_interval == 0:
                elapsed = time.time() - self.start_time
                rate = self.total_attempts / elapsed if elapsed > 0 else 0
                print(f"[Mining] {self.total_attempts:,} attempts | "
                      f"{rate:,.0f} hash/s | "
                      f"nonce: {nonce:,}")

    def stop(self):
        """Stop mining loop."""
        self.running = False


class MiningStats:
    """Track and persist mining statistics."""

    STATS_FILE = Path("/tmp/tencent_mining_stats.json")

    def __init__(self):
        self.data = self._load()

    def _load(self) -> dict:
        if self.STATS_FILE.exists():
            try:
                return json.loads(self.STATS_FILE.read_text())
            except Exception:
                pass
        return {
            "total_attempts": 0,
            "total_found": 0,
            "sessions": [],
            "best_rate": 0,
        }

    def _save(self):
        self.STATS_FILE.write_text(json.dumps(self.data, indent=2))

    def record_session(self, attempts: int, found: bool, elapsed: float, rate: float):
        self.data["total_attempts"] += attempts
        if found:
            self.data["total_found"] += 1
        if rate > self.data.get("best_rate", 0):
            self.data["best_rate"] = rate
        self.data["sessions"].append({
            "timestamp": time.time(),
            "attempts": attempts,
            "found": found,
            "elapsed": round(elapsed, 2),
            "rate": round(rate, 1),
        })
        # Keep only last 100 sessions
        self.data["sessions"] = self.data["sessions"][-100:]
        self._save()

    def summary(self) -> str:
        return (
            f"Total attempts: {self.data['total_attempts']:,}\n"
            f"Total found: {self.data['total_found']}\n"
            f"Best rate: {self.data.get('best_rate', 0):,.0f} hash/s"
        )


if __name__ == "__main__":
    # Example usage
    config = MiningConfig(
        contract_address="0x0000000000000000000000000000000000000000",
        chain_rpc="https://eth.llamarpc.com",
        chain_id=1,
        difficulty_target=4,
        batch_size=100_000,
    )
    miner = PoWMiner(private_key="demo", config=config)
    print(miner._get_block_number())
