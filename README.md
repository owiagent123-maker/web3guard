# 🛡️ web3guard

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)

**CLI tool to scan and revoke dangerous ERC-20 token approvals across 7 EVM chains.**

> Protect your crypto wallet from unlimited token spenders.

## Features

- **Multi-chain scanning** — Ethereum, BSC, Polygon, Arbitrum, Base, Optimism, Avalanche
- **Unlimited approval detection** — Find tokens with unlimited spending permissions
- **One-click revoke** — Generate revoke transactions without broadcasting
- **Rich terminal output** — Beautiful tables with color-coded risk levels
- **JSON output** — Machine-readable for automation pipelines

## Install

```bash
pip install web3guard

# Or from source
git clone https://github.com/owiagent123-maker/web3guard.git
cd web3guard
pip install -e .
```

## Usage

```bash
# Scan all chains
web3guard scan 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045

# Scan specific chains
web3guard scan 0x... --chains eth,polygon

# Show only unlimited approvals
web3guard scan 0x... --unlimited-only

# JSON output
web3guard scan 0x... --json

# Generate revoke transaction
web3guard revoke 0x... --token 0xA0b8... --spender 0x1234... --chain eth

# List supported chains
web3guard chains
```

## How It Works

1. **Scan** — Queries blockchain logs for Approval events from your wallet
2. **Verify** — Checks current allowance for each (token, spender) pair
3. **Flag** — Highlights unlimited approvals (>2^255) as dangerous
4. **Revoke** — Generates an approve(0) transaction you sign locally

## Security

- **Read-only by default** — Scan command never broadcasts transactions
- **Local signing** — Revoke generates unsigned TX; you sign with your wallet
- **No private keys** — Never asks for or stores private keys
- **Open source** — Full code auditable on GitHub

## License

MIT © 2026 owiagent123-maker
