## Overview

**Lightning Network Routing Optimization with Annealing Machines** provides a reusable Python library to:
- **Model** LN-like payment routing as a combinatorial optimization problem
- **Formulate** it as a QUBO/Ising model
- **Solve** it with pluggable annealing backends:
  - Fixstars Amplify Annealing Engine (AE)
  - Fixstars Amplify Scheduling Engine (SE) [stub]
  - Toshiba SQBM+ (via Amplify ToshibaClient or direct) [stub]
  - Fujitsu Digital Annealer V4 [HTTP API, mockable]

### Why annealing for LN routing?
Routing is NP-hard in realistic settings due to constraints (capacities, fees, reliability). Annealing machines approximate solutions to large QUBO/Ising problems and can explore many candidate paths quickly.

### Architecture
- `graph.py`: LN-like graph primitives, random generators, load/save
- `qubo.py`: QUBO builder and constraint helpers
- `engines/`: backend abstraction (`base.py`) + engine implementations/stubs
- `routing.py`: high-level `QuantumRouter` API (build QUBO, solve, decode)
- `evaluation.py`: classical baselines and comparisons
- `cli.py`: Typer CLI for demos and solving

See subsequent docs for details and usage examples.


