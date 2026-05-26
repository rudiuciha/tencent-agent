# 🤖 Tencent Agent — Autonomous Crypto Mining & On-Chain Automation

An autonomous AI agent framework for managing multi-chain crypto mining operations, wallet monitoring, and on-chain automation. Built on top of Hermes Agent with custom extensions for Web3 workflows.

## 🎯 Overview

Tencent Agent is a production-grade AI agent that operates 24/7 on a VPS, managing:

- **Proof-of-Work NFT Mining** — Brute-force nonce mining on EVM chains (Ethereum, Base, Arbitrum)
- **Proof of Machine Intelligence (PoMI)** — NARA Chain mining with automated quest answering
- **Multi-Wallet Management** — Automated batch operations across 10+ EVM wallets
- **On-Chain Monitoring** — Real-time transaction tracking via Blockscout API
- **Cross-Chain Bridging** — LayerZero, Stargate, Across, LI.FI integration
- **Token Swaps** — Uniswap V2/V3, 1inch, paraswap automation
- **Smart Contract Interaction** — NFT minting, airdrop claiming, DeFi operations

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│              Telegram / Discord Gateway          │
├─────────────────────────────────────────────────┤
│              Hermes Agent Core Loop             │
│  ┌──────────┐ ┌──────────┐ ┌────────────────┐  │
│  │ LLM Router│ │  Skills  │ │ Cron Scheduler │  │
│  │ (9Router) │ │ (m0-m13) │ │ (wallet monitor)│  │
│  └──────────┘ └──────────┘ └────────────────┘  │
├─────────────────────────────────────────────────┤
│              Web3 Execution Layer               │
│  ┌──────────┐ ┌──────────┐ ┌────────────────┐  │
│  │ EVM Wallet│ │   Swap   │ │    Bridge      │  │
│  │ Manager   │ │  Engine  │ │    Engine      │  │
│  └──────────┘ └──────────┘ └────────────────┘  │
│  ┌──────────┐ ┌──────────┐ ┌────────────────┐  │
│  │ PoW Miner│ │   NFT    │ │    Airdrop     │  │
│  │ (Nonce)   │ │  Engine  │ │    Runner      │  │
│  └──────────┘ └──────────┘ └────────────────┘  │
├─────────────────────────────────────────────────┤
│           Blockscout / RPC / WebSocket           │
│         (Ethereum, Base, Arbitrum, Polygon)      │
└─────────────────────────────────────────────────┘
```

## 🚀 Features

### Mining Operations
- **PoW NFT Mining**: Automated nonce brute-forcing with configurable difficulty targets
- **PoMI Mining**: NARA Chain quest answering + daily tweet boost for credits
- **Multi-pool support**: Switch between mining targets based on profitability

### Wallet Management
- **Single wallet mode**: Main wallet for high-value operations
- **Batch wallet mode**: 10+ wallets for airdrop farming and sybil operations
- **Encrypted storage**: Private keys stored in AES-encrypted ZIP files
- **Balance tracking**: Real-time ETH/token balance monitoring via Blockscout

### Monitoring & Alerts
- **Transaction alerts**: Real-time notification for incoming/outgoing transfers
- **Whale tracking**: Monitor large wallet movements
- **Gas price alerts**: Optimal transaction timing
- **Contract deployment alerts**: New token/NFT launch detection

### Cross-Chain Operations
- **Bridge routing**: Automatic best-rate bridge selection
- **Multi-chain portfolio**: Unified view across EVM chains
- **Gas optimization**: L2-first strategy for cost reduction

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Agent Framework | Hermes Agent (Python) |
| LLM Models | Xiaomi MiMo v2.5, Claude Sonnet/Opus, GPT-5.4 |
| Model Routing | 9Router (multi-provider) |
| Blockchain | web3.py, eth-account, eth-abi |
| API | Blockscout v2, Etherscan, DexScreener |
| Messaging | Telegram Bot API, Discord |
| Scheduling | Hermes Cron (custom scheduler) |
| VPS | Linux (Ubuntu 24.04) |

## 📁 Project Structure

```
tencent-agent/
├── src/
│   ├── mining/
│   │   ├── pow_miner.py         # PoW NFT nonce miner
│   │   ├── pomi_miner.py        # NARA Chain PoMI miner
│   │   └── mining_config.py     # Mining configuration
│   ├── wallet/
│   │   ├── wallet_manager.py    # Multi-wallet management
│   │   ├── balance_tracker.py   # Real-time balance tracking
│   │   └── tx_monitor.py        # Transaction monitoring
│   ├── defi/
│   │   ├── swap_engine.py       # Token swap automation
│   │   ├── bridge_engine.py     # Cross-chain bridging
│   │   └── nft_engine.py        # NFT mint/trade
│   └── monitoring/
│       ├── whale_tracker.py     # Whale wallet monitoring
│       ├── gas_optimizer.py     # Gas price optimization
│       └── alert_system.py      # Alert management
├── config/
│   ├── agent_config.yaml        # Agent configuration
│   ├── mining_config.yaml       # Mining parameters
│   └── wallet_config.yaml       # Wallet addresses
├── scripts/
│   ├── wallet_tx_monitor.py     # Transaction monitor cron script
│   ├── mining_runner.py         # Mining automation script
│   └── setup.sh                 # Setup script
├── docs/
│   ├── ARCHITECTURE.md          # System architecture
│   ├── MINING.md                # Mining guide
│   └── DEPLOYMENT.md            # Deployment guide
├── README.md
├── requirements.txt
└── .gitignore
```

## ⚡ Quick Start

```bash
# Clone
git clone https://github.com/Rudiuciha11/tencent-agent.git
cd tencent-agent

# Install dependencies
pip install -r requirements.txt

# Configure
cp config/agent_config.yaml.example config/agent_config.yaml
# Edit config with your settings

# Run
python src/mining/pow_miner.py
```

## 📊 Live Operations

This agent is currently running in production, managing:

- 🔗 **3+ EVM chains** (Ethereum, Base, Arbitrum)
- 👛 **10+ wallets** for batch operations
- ⛏️ **Active mining** across PoW and PoMI protocols
- 📱 **24/7 Telegram alerts** for all on-chain activity

## 🤝 Built With

- [Hermes Agent](https://github.com/NousResearch/hermes-agent) — Core agent framework
- [web3.py](https://web3py.readthedocs.io/) — EVM blockchain interaction
- [Blockscout](https://blockscout.com/) — Open-source block explorer API
- [Xiaomi MiMo](https://mimo.xiaomi.com/) — LLM for reasoning and code generation

## 📄 License

MIT License

---

*Built with ❤️ by Tencent Agent — Autonomous crypto operations powered by AI*
