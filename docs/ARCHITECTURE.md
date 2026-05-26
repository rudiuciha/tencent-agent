# 📐 Architecture

## System Overview

Tencent Agent is designed as a modular, autonomous system for managing crypto mining operations and on-chain automation.

```
                    ┌──────────────────────┐
                    │     User Interface    │
                    │   (Telegram / CLI)    │
                    └──────────┬───────────┘
                               │
                    ┌──────────▼───────────┐
                    │     Hermes Agent      │
                    │   (Core Orchestrator) │
                    │                       │
                    │  • Conversation Loop  │
                    │  • Tool Dispatch      │
                    │  • Memory / Skills    │
                    │  • Cron Scheduling    │
                    └──────────┬───────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
    ┌─────────▼─────────┐ ┌───▼────┐ ┌────────▼────────┐
    │   Mining Layer    │ │ Wallet │ │  Monitoring      │
    │                   │ │ Layer  │ │  Layer           │
    │ • PoW Miner       │ │        │ │                  │
    │ • PoMI Miner      │ │ • Mgmt │ │ • TX Monitor     │
    │ • Mining Stats    │ │ • Batch│ │ • Whale Track    │
    └─────────┬─────────┘ │ • Swap │ │ • Gas Alert      │
              │            └───┬────┘ │ • Alert System   │
              │                │      └────────┬────────┘
              └────────────────┼───────────────┘
                               │
                    ┌──────────▼───────────┐
                    │   Blockchain Layer    │
                    │                       │
                    │  • Blockscout API     │
                    │  • Ethereum RPC       │
                    │  • DEX APIs           │
                    │  • Multi-chain        │
                    └───────────────────────┘
```

## Module Responsibilities

### Mining Module
- **pow_miner.py**: Brute-force nonce mining for PoW NFT contracts
- **pomi_miner.py**: NARA Chain PoMI mining with quest answering
- **mining_config.py**: Per-chain mining parameters

### Wallet Module
- **wallet_manager.py**: Multi-wallet creation, import, balance tracking
- **balance_tracker.py**: Real-time balance monitoring across chains
- **tx_monitor.py**: Transaction detection and alert generation

### DeFi Module
- **swap_engine.py**: Token swap via DEX aggregators
- **bridge_engine.py**: Cross-chain bridge automation
- **nft_engine.py**: NFT minting and trading

### Monitoring Module
- **whale_tracker.py**: Large wallet movement detection
- **gas_optimizer.py**: Gas price monitoring and optimal timing
- **alert_system.py**: Multi-channel alert delivery (Telegram, Discord)

## Data Flow

1. **Cron triggers** → agent wakes up every N minutes
2. **State check** → load last known block, balances
3. **API calls** → Blockscout/RPC for new data
4. **Diff detection** → compare new vs cached state
5. **Alert generation** → format and deliver notifications
6. **Auto-actions** → execute mining, swaps, or bridges if configured
7. **State save** → persist for next cycle

## Security Model

- Private keys never leave the VPS
- Keys stored encrypted (AES-256)
- Wallet operations require explicit user confirmation
- All API keys in `.env`, never in code
- Sensitive data excluded from git via `.gitignore`
