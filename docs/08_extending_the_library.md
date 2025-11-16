## Extending the library

### Add a new cost term
- Modify `_edge_cost_msat` in `qubo.py` to include the new term (e.g., reliability weight).
- Expose weights via `build_routing_qubo` parameters as needed.

### Multi-path / multi-part payments
- Replace single-edge binary variables with flow variables per edge (multi-bit or discretized).
- Adjust flow conservation and capacity constraints to allow splitting.

### Integrate with a real LN node
- Add loaders that ingest real channel graphs (JSON/CSV adapters for node APIs).
- Keep credentials and networking isolated in `config.py` helpers.


