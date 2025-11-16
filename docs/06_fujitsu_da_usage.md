## Fujitsu Digital Annealer V4 usage

Access the DA QUBO API V4 via HTTP. Consult Fujitsu CaaS documentation for:
- Authentication
- QUBO submission endpoint and payload schema
- Result parsing

Environment variables used:
- `DA_API_BASE_URL`
- `DA_API_KEY` (or `DA_API_TOKEN`)
- `DA_API_TIMEOUT_SEC` (optional)
- `DA_API_SOLVE_PATH` (optional, default `/qubo/solve`)

If credentials are missing, the backend returns mock results for development.

Example:
```python
from ln_quantum_router.config import AnnealingBackendConfig
from ln_quantum_router.routing import QuantumRouter
from ln_quantum_router.graph import generate_random_graph

backend = AnnealingBackendConfig.from_env("FUJITSU_DA").build()
router = QuantumRouter(backend)
graph = generate_random_graph(6, 0.4, seed=1)
res = router.find_route(graph, "N0", "N4", 150_000, num_reads=20)
print(res.path, res.total_fee_msat)
```


