"""
Tencent Agent — Alert System
Multi-channel alert delivery for on-chain events.
"""

import json
import time
import urllib.request
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class AlertSeverity(Enum):
    INFO = "info"
    WARN = "warn"
    CRITICAL = "critical"


@dataclass
class Alert:
    """Alert message."""
    title: str
    message: str
    severity: AlertSeverity
    data: Optional[dict] = None
    timestamp: float = 0.0

    def __post_init__(self):
        if self.timestamp == 0.0:
            self.timestamp = time.time()


class AlertSystem:
    """
    Multi-channel alert delivery.
    
    Supports: Telegram, Discord, console.
    """

    def __init__(self, telegram_token: str = "", telegram_chat_id: str = ""):
        self.telegram_token = telegram_token
        self.telegram_chat_id = telegram_chat_id
        self.alert_history: list[dict] = []

    def send_telegram(self, message: str, parse_mode: str = "Markdown"):
        """Send alert via Telegram Bot API."""
        if not self.telegram_token or not self.telegram_chat_id:
            return False

        url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
        payload = json.dumps({
            "chat_id": self.telegram_chat_id,
            "text": message,
            "parse_mode": parse_mode,
        }).encode()

        try:
            req = urllib.request.Request(url, data=payload, headers={
                "Content-Type": "application/json",
            })
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status == 200
        except Exception:
            return False

    def format_alert(self, alert: Alert) -> str:
        """Format alert for delivery."""
        severity_icons = {
            AlertSeverity.INFO: "ℹ️",
            AlertSeverity.WARN: "⚠️",
            AlertSeverity.CRITICAL: "🚨",
        }
        icon = severity_icons.get(alert.severity, "📋")
        ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(alert.timestamp))

        lines = [
            f"{icon} **{alert.title}**",
            "",
            alert.message,
            "",
            f"🕐 {ts}",
        ]
        return "\n".join(lines)

    def send(self, alert: Alert, channels: list[str] = None):
        """Send alert to specified channels."""
        if channels is None:
            channels = ["console"]

        formatted = self.format_alert(alert)

        if "console" in channels:
            print(formatted)

        if "telegram" in channels:
            self.send_telegram(formatted)

        self.alert_history.append({
            "alert": alert.title,
            "severity": alert.severity.value,
            "timestamp": alert.timestamp,
            "channels": channels,
        })

    def whale_alert(self, direction: str, amount_eth: float,
                    address: str, chain: str = "ethereum"):
        """Pre-formatted whale transfer alert."""
        icon = "🐋"
        severity = AlertSeverity.CRITICAL if amount_eth >= 10 else AlertSeverity.WARN

        alert = Alert(
            title=f"{icon} WHALE TRANSFER {'IN' if direction == 'IN' else 'OUT'}",
            message=(
                f"Amount: **{amount_eth:.4f} ETH**\n"
                f"{'From' if direction == 'IN' else 'To'}: `{address}`\n"
                f"Chain: {chain}"
            ),
            severity=severity,
        )
        self.send(alert, channels=["console", "telegram"])

    def gas_alert(self, gas_price_gwei: float, threshold: float = 50.0):
        """Gas price alert."""
        if gas_price_gwei > threshold:
            alert = Alert(
                title="⛽ HIGH GAS PRICE",
                message=f"Gas: **{gas_price_gwei:.1f} gwei** (threshold: {threshold})",
                severity=AlertSeverity.WARN,
            )
            self.send(alert, channels=["console", "telegram"])

    def mining_found(self, chain: str, nonce: int, hash_val: str,
                     attempts: int, rate: float):
        """Mining success alert."""
        alert = Alert(
            title="⛏️ MINING TARGET FOUND",
            message=(
                f"Chain: {chain}\n"
                f"Nonce: `{nonce}`\n"
                f"Hash: `{hash_val}`\n"
                f"Attempts: {attempts:,}\n"
                f"Rate: {rate:,.0f} hash/s"
            ),
            severity=AlertSeverity.INFO,
        )
        self.send(alert, channels=["console", "telegram"])


if __name__ == "__main__":
    system = AlertSystem()
    system.whale_alert("IN", 15.5, "0xAbC123...def456")
    system.gas_alert(75.0, threshold=50.0)
    system.mining_found("ethereum", 1234567, "0x0000abc...", 5_000_000, 45000)
