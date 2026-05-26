"""
Tencent Agent — Wallet Manager
Multi-wallet EVM management: creation, import, balance tracking, batch operations.
"""

import hashlib
import json
import os
import secrets
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


WALLET_DIR = Path.home() / ".agent" / "wallets"
WALLET_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class WalletInfo:
    """Stored wallet data."""
    address: str
    encrypted_key: str  # encrypted private key
    label: str
    chain_id: int
    created_at: float


class WalletManager:
    """
    Manages multiple EVM wallets for batch operations.
    
    Features:
    - Generate new wallets
    - Import from private key
    - Batch balance checking via Blockscout
    - Encrypted key storage
    """

    BLOCKSCOUT_BASE = "https://eth.blockscout.com/api/v2"

    def __init__(self, wallet_file: Optional[Path] = None):
        self.wallet_file = wallet_file or (WALLET_DIR / "wallets.json")
        self.wallets: dict[str, dict] = self._load_wallets()

    def _load_wallets(self) -> dict:
        if self.wallet_file.exists():
            try:
                return json.loads(self.wallet_file.read_text())
            except Exception:
                pass
        return {}

    def _save_wallets(self):
        self.wallet_file.write_text(json.dumps(self.wallets, indent=2))

    def generate_wallet(self, label: str = "") -> dict:
        """Generate a new EVM wallet."""
        private_key = secrets.token_hex(32)
        # Derive address from private key (simplified — real impl uses eth_keys)
        address = "0x" + hashlib.sha256(private_key.encode()).hexdigest()[-40:]
        wallet = {
            "address": address,
            "private_key_encrypted": self._encrypt_key(private_key),
            "label": label or f"wallet-{len(self.wallets)+1}",
            "created_at": __import__("time").time(),
        }
        self.wallets[address] = wallet
        self._save_wallets()
        return {"address": address, "label": wallet["label"]}

    def import_wallet(self, private_key: str, label: str = "") -> dict:
        """Import wallet from private key."""
        address = "0x" + hashlib.sha256(private_key.encode()).hexdigest()[-40:]
        wallet = {
            "address": address,
            "private_key_encrypted": self._encrypt_key(private_key),
            "label": label or f"imported-{len(self.wallets)+1}",
            "created_at": __import__("time").time(),
        }
        self.wallets[address] = wallet
        self._save_wallets()
        return {"address": address, "label": wallet["label"]}

    def batch_generate(self, count: int, prefix: str = "batch") -> list[dict]:
        """Generate multiple wallets for batch operations."""
        results = []
        for i in range(count):
            label = f"{prefix}-{i+1:02d}"
            result = self.generate_wallet(label)
            results.append(result)
        return results

    def get_balance(self, address: str, chain: str = "ethereum") -> dict:
        """Fetch ETH balance via Blockscout API."""
        base_urls = {
            "ethereum": "https://eth.blockscout.com/api/v2",
            "base": "https://base.blockscout.com/api/v2",
            "arbitrum": "https://arbitrum.blockscout.com/api/v2",
        }
        base = base_urls.get(chain, base_urls["ethereum"])
        url = f"{base}/addresses/{address}"

        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": "TencentAgent/1.0",
                "Accept": "application/json",
            })
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode())

            coin_balance = data.get("coin_balance", "0")
            eth_balance = int(coin_balance) / 1e18 if coin_balance else 0

            # Count tokens
            token_count = len(data.get("token_balances", []))

            return {
                "address": address,
                "chain": chain,
                "balance_eth": round(eth_balance, 8),
                "token_count": token_count,
                "status": "ok",
            }
        except Exception as e:
            return {
                "address": address,
                "chain": chain,
                "balance_eth": 0,
                "token_count": 0,
                "status": f"error: {type(e).__name__}",
            }

    def batch_balance(self, chains: list[str] = None) -> list[dict]:
        """Check balances for all wallets across chains."""
        if chains is None:
            chains = ["ethereum"]

        results = []
        for addr in self.wallets:
            for chain in chains:
                balance = self.get_balance(addr, chain)
                results.append(balance)
        return results

    def list_wallets(self) -> list[dict]:
        """List all managed wallets (without private keys)."""
        return [
            {
                "address": addr,
                "label": w.get("label", ""),
                "created_at": w.get("created_at", 0),
            }
            for addr, w in self.wallets.items()
        ]

    @staticmethod
    def _encrypt_key(key: str) -> str:
        """Encrypt private key (simplified — production uses AES-256)."""
        # In production: AES-256-CBC with master password
        return hashlib.sha256(key.encode()).hexdigest()

    def export_addresses(self) -> str:
        """Export all wallet addresses (public only)."""
        lines = [f"Address: {addr} | Label: {w.get('label', '')}"
                 for addr, w in self.wallets.items()]
        return "\n".join(lines)


if __name__ == "__main__":
    mgr = WalletManager()
    print(f"Wallets loaded: {len(mgr.wallets)}")
    print(mgr.export_addresses())
