## Engine abstraction layer

The library defines a small interface so users can swap annealing backends:

```12:34:src/ln_quantum_router/engines/base.py
from dataclasses import dataclass
from typing import Dict, List

@dataclass
class AnnealSample:
    bitstring: Dict[int, int]
    energy: float

@dataclass
class AnnealResult:
    samples: List[AnnealSample]

class AnnealingBackend(abc.ABC):
    @abc.abstractmethod
    def solve_qubo(self, Q: QuboDict, num_reads: int = 100, **kwargs) -> AnnealResult:
        ...
```

To add a new engine, implement `AnnealingBackend` and return `AnnealResult`. Use `config.py` to read environment variables and construct the backend.


