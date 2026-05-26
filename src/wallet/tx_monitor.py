"""
Tencent Agent — Transaction Monitor
Real-time wallet transaction monitoring via Blockscout API.
"""

import json
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


STATE_FILE = Path("/tmp") / "wallet_tx_monitor.json"


@dataclass
class TxAlert:
    """Alert for a new transaction."""
    tx_hash: str
    direction: str  # "IN" or "OUT"
    value_eth: float
    from_addr: str
    to_addr: str
    block_number: int
    timestamp: str
    method: str
    status: str


class TransactionMonitor:
    """
    Monitors wallet transactions via Blockscout API.
    
    Detects new incoming/outgoing ETH + token transfers
    and generates formatted alerts.
    """

    def __init__(self, wallet_address: str, chain: str = "ethereum"):
        self.wallet = wallet_address.lower()
        self.chain = chain
        self.base_urls = {
            "ethereum": "https://eth.blockscout.com/api/v2",
            "base": "https://base.blockscout.com/api/v2",
            "arbitrum": "https://arbitrum.blockscout.com/api/v2",
        }
        self.base = self.base_urls.get(chain, self.base_urls["ethereum"])
        self.state = self._load_state()

    def _fetch(self, url: str) -> dict:
        """Fetch data from Blockscout API with retry."""
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={
                    "User-Agent": "TencentAgent/1.0",
                    "Accept": "application/json",
                })
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.loads(r.read().decode())
            except Exception as e:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
        return {}

    def _load_state(self) -> dict:
        if STATE_FILE.exists():
            try:
                return json.loads(STATE_FILE.read_text())
            except Exception:
                pass
        return {"last_block": 0, "initialized": False}

    def _save_state(self):
        STATE_FILE.write_text(json.dumps(self.state))

    def get_latest_txs(self) -> list[dict]:
        """Fetch latest transactions for the wallet."""
        url = f"{self.base}/addresses/{self.wallet}/transactions"
        data = self._fetch(url)
        return data.get("items", [])

    def get_token_transfers(self) -> list[dict]:
        """Fetch latest token transfers."""
        url = f"{self.base}/addresses/{self.wallet}/token-transfers"
        data = self._fetch(url)
        return data.get("items", [])

    def check_new_transactions(self) -> list[TxAlert]:
        """Check for new transactions since last check."""
        txs = self.get_latest_txs()
        last_block = self.state.get("last_block", 0)
        new_txs = []
        newest_block = last_block

        for tx in txs:
            block = tx.get("block_number", 0)
            if isinstance(block, str):
                block = int(block) if block.strip() else 0
            if block <= last_block:
                continue
            if block > newest_block:
                newest_block = block

            from_addr = (tx.get("from") or {}).get("hash", "").lower()
            to_addr = (tx.get("to") or {}).get("hash", "").lower()
            value = int(tx.get("value", "0") or 0) / 1e18

            direction = "OUT" if from_addr == self.wallet else "IN"

            alert = TxAlert(
                tx_hash=tx.get("hash", ""),
                direction=direction,
                value_eth=round(value, 8),
                from_addr=from_addr,
                to_addr=to_addr,
                block_number=block,
                timestamp=(tx.get("timestamp") or "")[:19].replace("T", " "),
                method=(tx.get("method") or "transfer").lower(),
                status=tx.get("status", "unknown"),
            )
            new_txs.append(alert)

        if newest_block > last_block:
            self.state["last_block"] = newest_block
            self.state["initialized"] = True
            self._save_state()

        return new_txs

    def format_alert(self, tx: TxAlert) -> str:
        """Format transaction alert for Telegram."""
        icon = "📤" if tx.direction == "OUT" else "📥"
        emoji = "✅" if tx.status == "ok" else "❌"

        if tx.value_eth >= 1:
            val = f"💰 {tx.value_eth:.6f} ETH"
        elif tx.value_eth > 0:
            val = f"✨ {tx.value_eth:.8f} ETH"
        else:
            val = f"⚙️ contract call ({tx.method})"

        return (
            f"{icon} **{tx.direction}** {emoji}\n"
            f"{val}\n"
            f"🔍 `etherscan.io/tx/{tx.tx_hash}`\n"
            f"🕐 {tx.timestamp}\n"
            f"🧱 Block: `{tx.block_number}`"
        )

    def run_continuous(self, interval: int = 60):
        """Run continuous monitoring loop."""
        print(f"[Monitor] Watching {self.wallet} on {self.chain}")
        print(f"[Monitor] Interval: {interval}s")

        while True:
            try:
                new_txs = self.check_new_transactions()
                if new_txs:
                    for tx in new_txs:
                        alert = self.format_alert(tx)
                        print(f"\n{'='*40}\n{alert}\n{'='*40}")
                else:
                    print(f"[Monitor] No new txs (block: {self.state.get('last_block', 0)})")
            except Exception as e:
                print(f"[Monitor] Error: {e}")

            time.sleep(interval)


if __name__ == "__main__":
    monitor = TransactionMonitor("0x31A3d773EEDf0CEf8e0fd1Af63533E5958b86b35")
    txs = monitor.check_new_transactions()
    print(f"Found {len(txs)} transactions")
    for tx in txs:
        print(monitor.format_alert(tx))
