## Fixstars Amplify AE usage

### Install
```bash
pip install amplify
```

### Configure
Obtain an Amplify AE API token from the Amplify portal (see official docs) and set:
```bash
export AMPLIFY_AE_TOKEN="your-token"
export AMPLIFY_AE_TIME_LIMIT_MS=1000
```

### Run demo
```bash
poetry run ln-qr demo --backend amplify_ae
```

### Minimal Python example
```python
from ln_quantum_router import QuantumRouter
from ln_quantum_router.config import AnnealingBackendConfig
from ln_quantum_router.graph import generate_random_graph

backend = AnnealingBackendConfig.from_env("AMPLIFY_AE").build()
router = QuantumRouter(backend=backend)
graph = generate_random_graph(8, 0.3, seed=42)
result = router.find_route(graph, "N0", "N5", 100_000, num_reads=50)
print(result.path, result.total_fee_msat, result.num_hops)
```


