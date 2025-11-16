# ln-quantum-router

Lightning Network Routing Optimization with Annealing Machines.

This library models Lightning Network (LN) payment routing as a combinatorial optimization problem, converts it to QUBO/Ising, and solves it using pluggable annealing backends:

- Fixstars Amplify Annealing Engine (AE)
- Fixstars Amplify Scheduling Engine (SE) [stub]
- Toshiba SQBM+ (via Amplify client or direct SDK) [stub]
- Fujitsu Digital Annealer V4 [stub with mock mode]

Key features:
- LN-like graph abstraction with capacities and fees
- QUBO builder encoding objective and constraints
- Backend abstraction to swap engines without changing high-level code
- High-level `QuantumRouter` API and Typer-based CLI
- Examples and GitBook-ready documentation

## Quickstart

Install with Poetry:

```bash
poetry install
poetry run ln-qr demo --backend amplify_ae
```

To use Amplify AE, set:
```bash
export AMPLIFY_AE_TOKEN="your-token"
export AMPLIFY_AE_TIME_LIMIT_MS=1000
```

For Fujitsu DA or Toshiba SQBM+ see docs/ for configuration and access notes. Stubs support mock mode if credentials are missing.

## Python API

```python
from ln_quantum_router import QuantumRouter
from ln_quantum_router.config import AnnealingBackendConfig
from ln_quantum_router.graph import generate_random_graph

backend = AnnealingBackendConfig.from_env("AMPLIFY_AE").build()
router = QuantumRouter(backend=backend)

graph = generate_random_graph(num_nodes=8, density=0.3, seed=42)
result = router.find_route(graph, source="N0", target="N5", amount=100_000, num_reads=100)

print(result.path, result.total_fee_msat, result.num_hops)
```

## Documentation
GitBook-ready markdown lives under `docs/`. Start with:
- docs/00_overview.md
- docs/01_lightning_network_basics.md
- docs/02_problem_formulation_qubo.md

## License
MIT


