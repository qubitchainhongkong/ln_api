from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict

import networkx as nx

from .graph import PaymentGraph
from .engines.base import AnnealingBackend, AnnealResult
from .qubo import build_routing_qubo, QuboModel


@dataclass
class RouteResult:
    path: List[str]  # node ids
    total_fee_msat: int
    num_hops: int
    raw_anneal_result: AnnealResult


class QuantumRouter:
    def __init__(self, backend: AnnealingBackend):
        self.backend = backend

    def find_route(
        self,
        graph: PaymentGraph,
        source: str,
        target: str,
        amount: int,
        num_reads: int = 100,
        **kwargs,
    ) -> RouteResult:
        model = build_routing_qubo(graph, source, target, amount, **kwargs)
        result = self.backend.solve_qubo(model.Q, num_reads=num_reads)
        best = result.best()

        path_nodes = self._decode_path(graph, model, best.bitstring, source, target)
        total_fee = self._compute_path_fee_msat(graph, path_nodes, amount)
        return RouteResult(
            path=path_nodes,
            total_fee_msat=int(total_fee),
            num_hops=max(0, len(path_nodes) - 1),
            raw_anneal_result=result,
        )

    @staticmethod
    def _decode_path(
        graph: PaymentGraph,
        model: QuboModel,
        bitstring: Dict[int, int],
        source: str,
        target: str,
    ) -> List[str]:
        g = graph.to_networkx()
        # Construct subgraph with selected edges
        selected_edges: List[Tuple[str, str]] = []
        for i, val in bitstring.items():
            if val == 1:
                u, v = model.index_to_edge[i]
                selected_edges.append((u, v))
        sg = nx.DiGraph()
        sg.add_nodes_from(g.nodes())
        sg.add_edges_from(selected_edges)

        # Try to extract a simple path from source to target
        try:
            # If multiple, choose the shortest in terms of edges
            paths = list(nx.all_simple_paths(sg, source=source, target=target, cutoff=len(g.nodes())))
            if len(paths) == 0:
                # Fall back to shortest path on the full graph (classical) for robustness
                return nx.shortest_path(g, source=source, target=target)
            return min(paths, key=lambda p: len(p))
        except Exception:
            # As a last resort, return [source, target] if directly connected else source only
            if g.has_edge(source, target):
                return [source, target]
            return [source]

    @staticmethod
    def _compute_path_fee_msat(graph: PaymentGraph, path: List[str], amount: int) -> int:
        if len(path) < 2:
            return 0
        g = graph.to_networkx()
        total = 0
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            data = g.get_edge_data(u, v)
            if data is None:
                continue
            base_fee_msat = int(data["base_fee_msat"])
            fee_rate_ppm = int(data["fee_rate_ppm"])
            amount_msat = amount * 1000
            proportional_msat = (fee_rate_ppm * amount_msat) // 1_000_000
            total += base_fee_msat + proportional_msat
        return int(total)


