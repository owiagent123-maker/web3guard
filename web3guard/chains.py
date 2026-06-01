"""Chain configurations for supported EVM networks."""

CHAINS = {
    "eth": {
        "name": "Ethereum",
        "chain_id": 1,
        "rpc": "https://eth.llamarpc.com",
        "explorer": "https://api.etherscan.io/api",
        "native": "ETH",
    },
    "bsc": {
        "name": "BNB Chain",
        "chain_id": 56,
        "rpc": "https://bsc-dataseed.binance.org",
        "explorer": "https://api.bscscan.com/api",
        "native": "BNB",
    },
    "polygon": {
        "name": "Polygon",
        "chain_id": 137,
        "rpc": "https://polygon-rpc.com",
        "explorer": "https://api.polygonscan.com/api",
        "native": "MATIC",
    },
    "arbitrum": {
        "name": "Arbitrum One",
        "chain_id": 42161,
        "rpc": "https://arb1.arbitrum.io/rpc",
        "explorer": "https://api.arbiscan.io/api",
        "native": "ETH",
    },
    "base": {
        "name": "Base",
        "chain_id": 8453,
        "rpc": "https://mainnet.base.org",
        "explorer": "https://api.basescan.org/api",
        "native": "ETH",
    },
    "optimism": {
        "name": "Optimism",
        "chain_id": 10,
        "rpc": "https://mainnet.optimism.io",
        "explorer": "https://api-optimistic.etherscan.io/api",
        "native": "ETH",
    },
    "avalanche": {
        "name": "Avalanche C-Chain",
        "chain_id": 43114,
        "rpc": "https://api.avax.network/ext/bc/C/rpc",
        "explorer": "https://api.snowtrace.io/api",
        "native": "AVAX",
    },
}

ERC20_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}, {"name": "_spender", "type": "address"}],
        "name": "allowance",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function",
    },
    {
        "constant": False,
        "inputs": [{"name": "_spender", "type": "address"}, {"name": "_value", "type": "uint256"}],
        "name": "approve",
        "outputs": [{"name": "", "type": "bool"}],
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [],
        "name": "symbol",
        "outputs": [{"name": "", "type": "string"}],
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "type": "function",
    },
]

MAX_UINT256 = 2**256 - 1
