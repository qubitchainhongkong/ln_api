## Problem formulation: QUBO

We encode routing as binary edge selection:
- Let `x_e ∈ {0,1}` indicate whether directed edge `e = (u→v)` is in the path.

### Objective (minimize)
- Total fees (base + proportional) and optional soft terms:
  - latency weight, reliability penalty
- QUBO diagonal terms collect per-edge costs.

### Constraints (penalized)
- **Capacity**: Disallow edges with capacity < amount
  - add large positive diagonal penalty to those edges
- **Flow conservation**:
  - For intermediate node `v`: `sum_in(v) - sum_out(v) = 0`
  - For source `s`: `sum_in(s) - sum_out(s) = -1`
  - For target `t`: `sum_in(t) - sum_out(t) = 1`
  - Add squared penalties `(sum_in - sum_out - b_v)^2`
- **Simple path** (discourage branching):
  - Add positive pairwise couplings between outgoing edges from the same node

See `qubo.py` for the exact construction and helper functions.


