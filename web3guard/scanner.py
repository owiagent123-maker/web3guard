"""Token approval scanner for EVM chains."""
import asyncio
from typing import Optional
from web3 import Web3
from web3.exceptions import ContractLogicError
from .chains import CHAINS, ERC20_ABI, MAX_UINT256


class ApprovalScanner:
    """Scan ERC-20 approvals for a wallet address."""

    def __init__(self, chains: Optional[list[str]] = None):
        self.chain_names = chains or list(CHAINS.keys())
        self.web3_instances: dict[str, Web3] = {}

    def _get_web3(self, chain: str) -> Web3:
        if chain not in self.web3_instances:
            cfg = CHAINS[chain]
            self.web3_instances[chain] = Web3(Web3.HTTPProvider(cfg["rpc"]))
        return self.web3_instances[chain]

    def get_approvals(self, wallet: str, chain: str) -> list[dict]:
        """Get all active approvals for a wallet on a single chain."""
        w3 = self._get_web3(chain)
        wallet = Web3.to_checksum_address(wallet)
        approvals = []

        # Get transfer events FROM this wallet
        try:
            # Use Transfer event logs to discover token interactions
            transfer_topic = Web3.keccak(text="Transfer(address,address,uint256)")
            approval_topic = Web3.keccak(text="Approval(address,address,uint256)")

            # Get Approval events
            logs = w3.eth.get_logs({
                "fromBlock": "0x" + format(w3.eth.block_number - 100000, 'x'),  # Last ~100K blocks
                "toBlock": "latest",
                "topics": [approval_topic, "0x" + "0" * 24 + wallet[2:].lower()],
            })

            seen = set()
            for log in logs:
                token_addr = log["address"]
                spender = "0x" + log["topics"][2].hex()[-40:]
                key = f"{token_addr}:{spender}"

                if key in seen:
                    continue
                seen.add(key)

                # Check current allowance
                try:
                    contract = w3.eth.contract(address=Web3.to_checksum_address(token_addr), abi=ERC20_ABI)
                    allowance = contract.functions.allowance(wallet, Web3.to_checksum_address(spender)).call()
                    if allowance > 0:
                        symbol = self._safe_call(contract.functions.symbol())
                        decimals = self._safe_call(contract.functions.decimals()) or 18
                        is_unlimited = allowance >= MAX_UINT256 // 2
                        approvals.append({
                            "chain": chain,
                            "token": token_addr,
                            "symbol": symbol or "???",
                            "spender": spender,
                            "allowance": allowance,
                            "allowance_human": self._format_amount(allowance, decimals),
                            "unlimited": is_unlimited,
                            "decimals": decimals,
                        })
                except Exception:
                    continue

        except Exception as e:
            return [{"chain": chain, "error": str(e)}]

        return approvals

    def scan_all_chains(self, wallet: str) -> dict[str, list]:
        """Scan approvals across all configured chains."""
        results = {}
        for chain in self.chain_names:
            try:
                results[chain] = self.get_approvals(wallet, chain)
            except Exception as e:
                results[chain] = [{"chain": chain, "error": str(e)}]
        return results

    @staticmethod
    def _safe_call(fn) -> any:
        try:
            return fn.call()
        except (ContractLogicError, Exception):
            return None

    @staticmethod
    def _format_amount(amount: int, decimals: int) -> str:
        if amount >= MAX_UINT256 // 2:
            return "UNLIMITED"
        human = amount / (10 ** decimals)
        if human >= 1e9:
            return f"{human/1e9:.2f}B"
        if human >= 1e6:
            return f"{human/1e6:.2f}M"
        if human >= 1e3:
            return f"{human/1e3:.2f}K"
        return f"{human:.4f}"
