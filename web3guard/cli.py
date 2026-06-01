"""CLI interface for web3guard."""
import click
from rich.console import Console
from rich.table import Table
from rich import box
from .scanner import ApprovalScanner
from .chains import CHAINS

console = Console()


@click.group()
@click.version_option(version="1.0.0", prog_name="web3guard")
def main():
    """🛡️ web3guard — Scan and revoke dangerous ERC-20 approvals."""
    pass


@main.command()
@click.argument("wallet")
@click.option("--chains", "-c", default="eth,bsc,polygon,arbitrum,base,optimism,avalanche", help="Comma-separated chain names")
@click.option("--unlimited-only", "-u", is_flag=True, help="Show only unlimited approvals")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON")
def scan(wallet, chains, unlimited_only, as_json):
    """Scan a wallet for active token approvals."""
    chain_list = [c.strip() for c in chains.split(",")]
    scanner = ApprovalScanner(chain_list)

    console.print(f"\n[bold cyan]Scanning[/] {wallet}")
    console.print(f"[dim]Chains: {', '.join(chain_list)}[/]\n")

    results = scanner.scan_all_chains(wallet)

    if as_json:
        import json
        all_approvals = []
        for chain_approvals in results.values():
            all_approvals.extend(chain_approvals)
        console.print(json.dumps(all_approvals, indent=2))
        return

    total = 0
    dangerous = 0

    for chain, approvals in results.items():
        if not approvals or (len(approvals) == 1 and "error" in approvals[0]):
            console.print(f"[dim]{chain}: no approvals found[/]")
            continue

        table = Table(
            title=f"[bold]{CHAINS.get(chain, {}).get('name', chain)}[/]",
            box=box.ROUNDED,
            show_lines=True,
        )
        table.add_column("Token", style="cyan", width=10)
        table.add_column("Spender", style="yellow", width=44)
        table.add_column("Allowance", justify="right", width=14)
        table.add_column("Status", width=12)

        for a in approvals:
            if "error" in a:
                continue
            if unlimited_only and not a.get("unlimited"):
                continue

            total += 1
            status = "[bold red]⚠ UNLIMITED[/]" if a["unlimited"] else "[green]✓ OK[/]"
            if a["unlimited"]:
                dangerous += 1

            table.add_row(
                a.get("symbol", "???"),
                a["spender"],
                a["allowance_human"],
                status,
            )

        console.print(table)
        console.print()

    console.print(f"[bold]Total approvals:[/] {total}")
    if dangerous:
        console.print(f"[bold red]⚠ {dangerous} unlimited approvals found![/] Use [cyan]web3guard revoke[/] to revoke.")
    else:
        console.print("[green]✓ No dangerous unlimited approvals found.[/]")


@main.command()
@click.argument("wallet")
@click.option("--chain", "-c", default="eth", help="Chain name")
@click.option("--token", "-t", required=True, help="Token contract address")
@click.option("--spender", "-s", required=True, help="Spender address to revoke")
def revoke(wallet, chain, token, spender):
    """Generate a revoke transaction (does NOT broadcast)."""
    from web3 import Web3
    from .chains import ERC20_ABI

    cfg = CHAINS[chain]
    w3 = Web3(Web3.HTTPProvider(cfg["rpc"]))
    contract = w3.eth.contract(address=Web3.to_checksum_address(token), abi=ERC20_ABI)

    tx = contract.functions.approve(Web3.to_checksum_address(spender), 0).build_transaction({
        "from": Web3.to_checksum_address(wallet),
        "nonce": w3.eth.get_transaction_count(Web3.to_checksum_address(wallet)),
        "gas": 60000,
        "gasPrice": w3.eth.gas_price,
        "chainId": cfg["chain_id"],
    })

    console.print("\n[bold]Revoke transaction generated:[/]")
    console.print(f"  Chain:    {cfg['name']}")
    console.print(f"  Token:    {token}")
    console.print(f"  Spender:  {spender}")
    console.print(f"  Gas est:  {tx['gas']}")
    console.print(f"\n[dim]Sign and broadcast this transaction with your wallet to revoke approval.[/]\n")
    console.print(f"[dim]TX data: {tx['data']}[/]")


@main.command()
def chains():
    """List supported chains."""
    table = Table(title="Supported Chains", box=box.ROUNDED)
    table.add_column("Key", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Chain ID", justify="right")
    table.add_column("RPC")

    for key, cfg in CHAINS.items():
        table.add_row(key, cfg["name"], str(cfg["chain_id"]), cfg["rpc"])

    console.print(table)


if __name__ == "__main__":
    main()
