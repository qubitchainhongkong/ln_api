from __future__ import annotations

import json
from typing import Optional

import typer

from .config import AnnealingBackendConfig
from .graph import PaymentGraph, generate_random_graph
from .routing import QuantumRouter
from .evaluation import classical_route

app = typer.Typer(add_completion=False, help="LN Quantum Router CLI")


@app.command()
def list_backends() -> None:
    typer.echo("Available backends (configure via environment variables):")
    typer.echo("- amplify_ae (requires AMPLIFY_AE_TOKEN)")
    typer.echo("- amplify_se (stub)")
    typer.echo("- toshiba_sqbm (via Amplify ToshibaClient or implement direct)")
    typer.echo("- fujitsu_da (uses DA_API_BASE_URL and DA_API_KEY; mock if missing)")


@app.command()
def demo(
    backend: str = typer.Option("amplify_ae", help="Backend: amplify_ae|amplify_se|toshiba_sqbm|fujitsu_da"),
    num_nodes: int = typer.Option(8, help="Number of nodes"),
    density: float = typer.Option(0.3, help="Edge density (0-1)"),
    source: str = typer.Option("N0", help="Source node"),
    target: str = typer.Option("N5", help="Target node"),
    amount: int = typer.Option(100_000, help="Amount in satoshis"),
    num_reads: int = typer.Option(50, help="Number of reads/samples for annealer"),
    seed: Optional[int] = typer.Option(42, help="Random seed"),
) -> None:
    graph = generate_random_graph(num_nodes=num_nodes, density=density, seed=seed)
    backend_cfg = AnnealingBackendConfig.from_env(backend_map(backend))
    engine = backend_cfg.build()
    router = QuantumRouter(engine)
    result = router.find_route(graph, source, target, amount, num_reads=num_reads)
    base = classical_route(graph, source, target, amount)

    typer.echo("Classical baseline:")
    typer.echo(f"- path: {base.path}")
    typer.echo(f"- total_fee_msat: {base.total_fee_msat}")
    typer.echo(f"- hops: {base.num_hops}")

    typer.echo("\nQuantum-inspired result:")
    typer.echo(f"- path: {result.path}")
    typer.echo(f"- total_fee_msat: {result.total_fee_msat}")
    typer.echo(f"- hops: {result.num_hops}")


@app.command()
def solve(
    graph_path: str = typer.Option(..., "--graph", help="Path to graph JSON or CSV"),
    is_csv: bool = typer.Option(False, help="Set if graph_path is a CSV edge list"),
    backend: str = typer.Option("amplify_ae", help="Backend: amplify_ae|amplify_se|toshiba_sqbm|fujitsu_da"),
    source: str = typer.Option(..., help="Source node"),
    target: str = typer.Option(..., help="Target node"),
    amount: int = typer.Option(..., help="Amount in satoshis"),
    num_reads: int = typer.Option(50, help="Number of reads/samples for annealer"),
) -> None:
    if is_csv:
        graph = PaymentGraph.from_csv_edges(graph_path)
    else:
        graph = PaymentGraph.from_json_file(graph_path)
    backend_cfg = AnnealingBackendConfig.from_env(backend_map(backend))
    engine = backend_cfg.build()
    router = QuantumRouter(engine)
    result = router.find_route(graph, source, target, amount, num_reads=num_reads)
    typer.echo(json.dumps({
        "path": result.path,
        "total_fee_msat": result.total_fee_msat,
        "num_hops": result.num_hops,
    }, indent=2))


def backend_map(name: str) -> str:
    n = name.strip().upper()
    if n in ("AMPLIFY_AE", "AE", "AMPLIFYAE", "AMPLIFY-AE", "AMPLIFY_AE_BACKEND"):
        return "AMPLIFY_AE"
    if n in ("AMPLIFY_SE", "SE", "AMPLIFYSE", "AMPLIFY-SE", "AMPLIFY_SE_BACKEND"):
        return "AMPLIFY_SE"
    if n in ("TOSHIBA_SQBM", "SQBM", "TOSHIBA", "TOSHIBA-SQBM"):
        return "TOSHIBA_SQBM"
    if n in ("FUJITSU_DA", "DA", "FUJITSU", "FUJITSU-DA"):
        return "FUJITSU_DA"
    raise typer.BadParameter(f"Unknown backend name: {name}")


