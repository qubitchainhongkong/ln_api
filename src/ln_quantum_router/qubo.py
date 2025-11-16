from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple, List

import networkx as nx

from .graph import PaymentGraph


QuboDict = Dict[Tuple[int, int], float]


@dataclass
class QuboModel:
    Q: QuboDict
    index_to_edge: Dict[int, Tuple[str, str]]
    edge_to_index: Dict[Tuple[str, str], int]


def _edge_cost_msat(g: nx.DiGraph, u: str, v: str, amount_sat: int) -> float:
    data = g.get_edge_data(u, v)
    base_fee_msat = int(data["base_fee_msat"])
    fee_rate_ppm = int(data["fee_rate_ppm"])
    amount_msat = amount_sat * 1000
    proportional_msat = (fee_rate_ppm * amount_msat) / 1_000_000.0
    # small incentive to prefer lower latency and higher reliability
    reliability = float(data.get("reliability", 1.0))
    latency_ms = float(data.get("latency_ms", 1.0))
    reliability_penalty = (1.0 - reliability) * 100.0
    latency_weight = 0.1  # ms to msat scaling (tunable)
    return base_fee_msat + proportional_msat + reliability_penalty + (latency_weight * latency_ms)


def build_routing_qubo(
    graph: PaymentGraph,
    source: str,
    target: str,
    amount: int,
    penalty_flow: float = 10.0,
    penalty_capacity: float = 10.0,
    penalty_simple_path: float = 5.0,
) -> QuboModel:
    """Build a QUBO for LN routing with binary edge selection variables."""
    g = graph.to_networkx()
    # map each directed edge to index
    index_to_edge: Dict[int, Tuple[str, str]] = {}
    edge_to_index: Dict[Tuple[str, str], int] = {}
    for idx, (u, v) in enumerate(g.edges()):
        index_to_edge[idx] = (u, v)
        edge_to_index[(u, v)] = idx
    Q: QuboDict = {}

    # Objective: sum of fees and soft preferences
    for (u, v), i in edge_to_index.items():
        cost = _edge_cost_msat(g, u, v, amount)
        Q[(i, i)] = Q.get((i, i), 0.0) + float(cost)

    # Capacity constraint: penalize using edges without enough capacity
    add_capacity_terms(Q, g, edge_to_index, amount, penalty_capacity)

    # Flow conservation for all nodes except source/target
    add_flow_conservation_terms(Q, g, edge_to_index, source, target, penalty_flow)

    # Simple path discouragement: penalize multiple outgoing selections
    add_simple_path_terms(Q, g, edge_to_index, penalty_simple_path)

    return QuboModel(Q=Q, index_to_edge=index_to_edge, edge_to_index=edge_to_index)


def add_capacity_terms(
    Q: QuboDict,
    g: nx.DiGraph,
    edge_to_index: Dict[Tuple[str, str], int],
    amount: int,
    penalty: float,
) -> None:
    for (u, v) in g.edges():
        cap = int(g[u][v]["capacity"])
        if cap < amount:
            i = edge_to_index[(u, v)]
            Q[(i, i)] = Q.get((i, i), 0.0) + penalty * 1000.0


def add_flow_conservation_terms(
    Q: QuboDict,
    g: nx.DiGraph,
    edge_to_index: Dict[Tuple[str, str], int],
    source: str,
    target: str,
    penalty: float,
) -> None:
    """Enforce sum_in(v) - sum_out(v) == 0 for intermediates, == 1 for target, == -1 for source.

    We add a squared penalty term for each node:
      (sum_in - sum_out - b_v)^2 with b_v in {-1, 0, 1}
    Expanding adds linear and pairwise terms into Q.
    """
    nodes = list(g.nodes())
    for v in nodes:
        incoming = [edge_to_index[(u, v)] for u in g.predecessors(v)]
        outgoing = [edge_to_index[(v, w)] for w in g.successors(v)]
        if v == source:
            b_v = -1.0
        elif v == target:
            b_v = 1.0
        else:
            b_v = 0.0

        # Build list with +1 for incoming, -1 for outgoing
        vars_signed: List[Tuple[int, float]] = []
        for i in incoming:
            vars_signed.append((i, 1.0))
        for j in outgoing:
            vars_signed.append((j, -1.0))

        # (sum a_k x_k - b_v)^2 = sum a_k^2 x_k + 2 sum_{i<j} a_i a_j x_i x_j - 2 b_v sum a_k x_k + b_v^2
        # Add linear terms
        for (i, a) in vars_signed:
            Q[(i, i)] = Q.get((i, i), 0.0) + penalty * (a * a)
            Q[(i, i)] = Q.get((i, i), 0.0) - penalty * 2.0 * b_v * a
        # Pairwise terms
        for idx_m in range(len(vars_signed)):
            i, a_i = vars_signed[idx_m]
            for idx_n in range(idx_m + 1, len(vars_signed)):
                j, a_j = vars_signed[idx_n]
                key = (min(i, j), max(i, j))
                Q[key] = Q.get(key, 0.0) + penalty * 2.0 * a_i * a_j
        # Constant term penalty * b_v^2 is omitted (does not affect argmin)


def add_simple_path_terms(
    Q: QuboDict,
    g: nx.DiGraph,
    edge_to_index: Dict[Tuple[str, str], int],
    penalty: float,
) -> None:
    """Discourage branching by penalizing selecting multiple outgoing edges from a node."""
    for v in g.nodes():
        out_vars = [edge_to_index[(v, w)] for w in g.successors(v)]
        # Add positive pairwise coupling between all outgoing edges to discourage selecting >1
        for m in range(len(out_vars)):
            i = out_vars[m]
            for n in range(m + 1, len(out_vars)):
                j = out_vars[n]
                key = (min(i, j), max(i, j))
                Q[key] = Q.get(key, 0.0) + penalty


