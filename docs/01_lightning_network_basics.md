## Lightning Network basics (simplified)

The Lightning Network (LN) is a layer-2 network of payment channels:
- **Nodes** represent participants.
- **Channels** are bidirectional links with a current capacity.
- **Fees** include a base fee and a proportional fee (ppm).
- **Routing** sends a payment from source to target across channels with enough capacity.

This library uses a simplified model:
- Static channel capacities and fees
- Optional reliability and latency attributes
- Single-path routing (no multi-part payments in this version)

Real LN includes dynamic liquidity, channel policies, and multi-part payments. This library focuses on the QUBO formulation for educational and research use.


