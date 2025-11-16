## CLI and API examples

### CLI
- List backends:
```bash
poetry run ln-qr list-backends
```
- Run demo:
```bash
poetry run ln-qr demo --backend amplify_ae
```
- Solve from a JSON graph:
```bash
poetry run ln-qr solve --graph path/to/graph.json --source Alice --target Bob --amount 100000 --backend amplify_ae
```

### Python API
```python
from ln_quantum_router import QuantumRouter
from ln_quantum_router.config import AnnealingBackendConfig
from ln_quantum_router.graph import PaymentGraph, generate_random_graph

backend = AnnealingBackendConfig.from_env("AMPLIFY_AE").build()
router = QuantumRouter(backend)
g = generate_random_graph(8, 0.3, seed=42)
res = router.find_route(g, "N0", "N5", 100_000, num_reads=50)
print(res.path, res.total_fee_msat, res.num_hops)
```

## CLI and API examples

### CLI
- List backends:
```bash
poetry run ln-qr list-backends
```
- Run demo:
```bash
poetry run ln-qr demo --backend amplify_ae
```
- Solve from a JSON graph:
```bash
poetry run ln-qr solve --graph path/to/graph.json --source Alice --target Bob --amount 100000 --backend amplify_ae
```

### Python API
```python
from ln_quantum_router import QuantumRouter
from ln_quantum_router.config import AnnealingBackendConfig
from ln_quantum_router.graph import PaymentGraph, generate_random_graph

backend = AnnealingBackendConfig.from_env("AMPLIFY_AE").build()
router = QuantumRouter(backend)
g = generate_random_graph(8, 0.3, seed=42)
res = router.find_route(g, "N0", "N5", 100_000, num_reads=50)
print(res.path, res.total_fee_msat, res.num_hops)
```


