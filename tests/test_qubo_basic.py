from __future__ import annotations

from ln_quantum_router.graph import generate_random_graph
from ln_quantum_router.qubo import build_routing_qubo


def test_qubo_build_smoke():
    g = generate_random_graph(5, 0.6, seed=1)
    model = build_routing_qubo(g, "N0", "N4", amount=100_000)
    assert isinstance(model.Q, dict)
    assert len(model.Q) > 0
    # indices should be consistent
    assert len(model.index_to_edge) == len(model.edge_to_index)


