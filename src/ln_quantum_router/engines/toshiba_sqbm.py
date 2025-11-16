from __future__ import annotations

from typing import Optional

from .base import AnnealingBackend, AnnealResult, AnnealSample
from ..qubo import QuboDict


class ToshibaSQBMBackend(AnnealingBackend):
    """Toshiba SQBM+ backend.

    Two access modes are commonly used:
      1) via Amplify ToshibaClient (recommended if you already use Amplify)
      2) via direct SQBM+ API / Azure Quantum Python SDK

    This implementation prioritizes Amplify ToshibaClient if available and `url` is provided.
    Otherwise, acts as a stub and raises NotImplementedError to signal extension points.
    """

    def __init__(self, url: Optional[str], timeout_sec: int = 5):
        self.url = url
        self.timeout_sec = timeout_sec

    def solve_qubo(self, Q: QuboDict, num_reads: int = 100, **kwargs) -> AnnealResult:
        if self.url:
            try:
                from amplify import BinarySymbolGenerator
                from amplify import Solver
                from amplify.client import ToshibaClient
            except Exception as e:
                raise RuntimeError(
                    "Amplify SDK not installed. Install with `pip install amplify` to use ToshibaClient."
                ) from e

            # Build expression as in AE backend
            max_index = -1
            for (i, j) in Q.keys():
                max_index = max(max_index, i, j)
            num_variables = max_index + 1

            gen = BinarySymbolGenerator()
            x = gen.array(num_variables)
            expression = 0
            for (i, j), coeff in Q.items():
                if i == j:
                    expression += coeff * x[i]
                else:
                    expression += coeff * x[i] * x[j]

            client = ToshibaClient()
            client.url = self.url  # type: ignore[attr-defined]
            try:
                client.parameters.timeout = int(self.timeout_sec)  # type: ignore[attr-defined]
            except Exception:
                pass
            solver = Solver(client)
            result = solver.solve(expression, num_reads=num_reads)
            samples = []
            for sol in result:
                bitstring = {i: int(sol.values[i]) for i in range(num_variables)}
                energy = float(sol.value)
                samples.append(AnnealSample(bitstring=bitstring, energy=energy))
            return AnnealResult(samples=samples)

        # Otherwise, advise the user to implement direct SQBM+ access
        raise NotImplementedError(
            "Direct SQBM+ or Azure Quantum SDK path not implemented. "
            "Provide SQBM_ENDPOINT to use Amplify ToshibaClient mode, or extend this backend."
        )


