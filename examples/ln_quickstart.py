from __future__ import annotations

from ln_quantum_router import QuantumRouter
from ln_quantum_router.config import AnnealingBackendConfig
from ln_quantum_router.graph import generate_random_graph


def main() -> None:
    backend = AnnealingBackendConfig.from_env("AMPLIFY_AE").build()
    router = QuantumRouter(backend=backend)
    graph = generate_random_graph(num_nodes=8, density=0.3, seed=123)
    result = router.find_route(graph, source="N0", target="N5", amount=100_000, num_reads=50)
    print("Path:", result.path)
    print("Total fee (msat):", result.total_fee_msat)
    print("Hops:", result.num_hops)


if __name__ == "__main__":
    main()


