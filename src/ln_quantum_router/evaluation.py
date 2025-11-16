from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import networkx as nx

from .graph import PaymentGraph
from .routing import QuantumRouter, RouteResult


def _edge_cost(g: nx.DiGraph, u: str, v: str, amount: int) -> float:
    data = g.get_edge_data(u, v)
    base_fee_msat = int(data["base_fee_msat"])
    fee_rate_ppm = int(data["fee_rate_ppm"])
    latency_ms = float(data.get("latency_ms", 1.0))
    amount_msat = amount * 1000
    proportional_msat = (fee_rate_ppm * amount_msat) / 1_000_000.0
    return base_fee_msat + proportional_msat + 0.1 * latency_ms


def classical_route(graph: PaymentGraph, source: str, target: str, amount: int) -> RouteResult:
    g = graph.to_networkx()
    for u, v in g.edges():
        g[u][v]["weight"] = _edge_cost(g, u, v, amount)
    path = nx.shortest_path(g, source=source, target=target, weight="weight")
    # compute fee
    total_fee_msat = 0
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        total_fee_msat += int(_edge_cost(g, u, v, amount))
    return RouteResult(path=path, total_fee_msat=total_fee_msat, num_hops=len(path) - 1, raw_anneal_result=None)  # type: ignore[arg-type]


def compare_classical_vs_quantum(
    router: QuantumRouter,
    graph: PaymentGraph,
    source: str,
    target: str,
    amount: int,
    num_reads: int = 100,
) -> Tuple[RouteResult, RouteResult]:
    classical = classical_route(graph, source, target, amount)
    quantum = router.find_route(graph, source, target, amount, num_reads=num_reads)
    return classical, quantum


