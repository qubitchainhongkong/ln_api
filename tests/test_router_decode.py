from __future__ import annotations

from ln_quantum_router.graph import generate_random_graph
from ln_quantum_router.routing import QuantumRouter
from ln_quantum_router.engines.base import AnnealingBackend, AnnealResult, AnnealSample
from ln_quantum_router.qubo import QuboDict


class MockBackend(AnnealingBackend):
    def solve_qubo(self, Q: QuboDict, num_reads: int = 100, **kwargs) -> AnnealResult:
        # Select zero vector (no edges) and rely on classical fallback path in decoding
        n = 1 + max(max(i, j) for (i, j) in Q.keys())
        zero = {i: 0 for i in range(n)}
        return AnnealResult(samples=[AnnealSample(bitstring=zero, energy=0.0)])


def test_router_decode_path_fallback():
    g = generate_random_graph(6, 0.5, seed=2)
    router = QuantumRouter(backend=MockBackend())
    res = router.find_route(g, source="N0", target="N5", amount=50_000, num_reads=1)
    assert len(res.path) >= 2
    assert res.num_hops == len(res.path) - 1


