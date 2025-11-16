from __future__ import annotations

import csv
import json
import random
from typing import Dict, List, Tuple, Optional

import networkx as nx
from pydantic import BaseModel, Field, model_validator


class Channel(BaseModel):
    id: str
    node_u: str
    node_v: str
    capacity: int
    base_fee_msat: int
    fee_rate_ppm: int
    reliability: float = 1.0
    latency_ms: float = 1.0

    @model_validator(mode="after")
    def validate_values(self) -> "Channel":
        if self.capacity < 0:
            raise ValueError("capacity must be non-negative")
        if self.base_fee_msat < 0:
            raise ValueError("base_fee_msat must be non-negative")
        if self.fee_rate_ppm < 0:
            raise ValueError("fee_rate_ppm must be non-negative")
        if not (0.0 < self.reliability <= 1.0):
            raise ValueError("reliability must be in (0, 1]")
        if self.latency_ms <= 0:
            raise ValueError("latency_ms must be positive")
        return self

    def directed_edge_ids(self) -> Tuple[str, str]:
        return (f"{self.id}:{self.node_u}->{self.node_v}", f"{self.id}:{self.node_v}->{self.node_u}")

    def fee_msat_for(self, amount_sat: int) -> int:
        # amount in satoshis; fee_rate_ppm applies to amount in msat (ppm)
        amount_msat = amount_sat * 1000
        proportional_msat = (self.fee_rate_ppm * amount_msat) // 1_000_000
        return self.base_fee_msat + proportional_msat


class PaymentGraph(BaseModel):
    nodes: List[str] = Field(default_factory=list)
    channels: List[Channel] = Field(default_factory=list)

    def to_networkx(self) -> "nx.DiGraph":
        g = nx.DiGraph()
        for n in self.nodes:
            g.add_node(n)
        for ch in self.channels:
            # add both directions
            fee_u_v = {
                "capacity": ch.capacity,
                "base_fee_msat": ch.base_fee_msat,
                "fee_rate_ppm": ch.fee_rate_ppm,
                "reliability": ch.reliability,
                "latency_ms": ch.latency_ms,
                "channel_id": ch.id,
            }
            fee_v_u = dict(fee_u_v)
            g.add_edge(ch.node_u, ch.node_v, **fee_u_v)
            g.add_edge(ch.node_v, ch.node_u, **fee_v_u)
        return g

    def edge_list(self) -> List[Tuple[str, str, Dict[str, float]]]:
        g = self.to_networkx()
        return list(g.edges(data=True))

    def to_json(self) -> str:
        return self.model_dump_json(indent=2)

    @staticmethod
    def from_json_str(s: str) -> "PaymentGraph":
        data = json.loads(s)
        return PaymentGraph(**data)

    @staticmethod
    def from_json_file(path: str) -> "PaymentGraph":
        with open(path, "r", encoding="utf-8") as f:
            return PaymentGraph.from_json_str(f.read())

    @staticmethod
    def from_csv_edges(path: str) -> "PaymentGraph":
        nodes: set[str] = set()
        channels: List[Channel] = []
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                ch = Channel(
                    id=row["id"],
                    node_u=row["node_u"],
                    node_v=row["node_v"],
                    capacity=int(row["capacity"]),
                    base_fee_msat=int(row["base_fee_msat"]),
                    fee_rate_ppm=int(row["fee_rate_ppm"]),
                    reliability=float(row.get("reliability", 1.0)),
                    latency_ms=float(row.get("latency_ms", 1.0)),
                )
                channels.append(ch)
                nodes.add(ch.node_u)
                nodes.add(ch.node_v)
        return PaymentGraph(nodes=sorted(nodes), channels=channels)


def generate_random_graph(
    num_nodes: int,
    density: float = 0.3,
    min_capacity: int = 50_000,
    max_capacity: int = 5_000_000,
    base_fee_range_msat: Tuple[int, int] = (1, 1000),
    fee_rate_ppm_range: Tuple[int, int] = (1, 2000),
    reliability_range: Tuple[float, float] = (0.8, 1.0),
    latency_range_ms: Tuple[float, float] = (1.0, 50.0),
    seed: Optional[int] = None,
) -> PaymentGraph:
    rnd = random.Random(seed)
    nodes = [f"N{i}" for i in range(num_nodes)]
    channels: List[Channel] = []
    # generate undirected edges with given density
    for i in range(num_nodes):
        for j in range(i + 1, num_nodes):
            if rnd.random() <= density:
                cap = rnd.randint(min_capacity, max_capacity)
                base_fee = rnd.randint(*base_fee_range_msat)
                fee_ppm = rnd.randint(*fee_rate_ppm_range)
                rel = rnd.uniform(*reliability_range)
                lat = rnd.uniform(*latency_range_ms)
                ch = Channel(
                    id=f"ch_{i}_{j}",
                    node_u=nodes[i],
                    node_v=nodes[j],
                    capacity=cap,
                    base_fee_msat=base_fee,
                    fee_rate_ppm=fee_ppm,
                    reliability=rel,
                    latency_ms=lat,
                )
                channels.append(ch)
    return PaymentGraph(nodes=nodes, channels=channels)


