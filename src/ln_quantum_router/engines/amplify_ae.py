from __future__ import annotations

from datetime import timedelta
from typing import Optional

from .base import AnnealingBackend, AnnealResult, AnnealSample
from ..qubo import QuboDict


class AmplifyAEBackend(AnnealingBackend):
    """Fixstars Amplify Annealing Engine backend.

    Requires `amplify` package and a valid AMPLIFY token.
    Env vars typically needed:
      - AMPLIFY_AE_TOKEN
      - AMPLIFY_AE_TIME_LIMIT_MS
      - AMPLIFY_AE_SOLVER (default "Constraint")
    """

    def __init__(self, token: Optional[str], time_limit_ms: int = 1000, solver_name: str = "Constraint"):
        self.token = token
        self.time_limit_ms = time_limit_ms
        self.solver_name = solver_name

    def solve_qubo(self, Q: QuboDict, num_reads: int = 100, **kwargs) -> AnnealResult:
        if self.token is None or len(self.token.strip()) == 0:
            raise RuntimeError(
                "Amplify AE token is missing. Set AMPLIFY_AE_TOKEN or provide token in config."
            )
        try:
            # Lazy import to avoid hard dependency unless used
            from amplify import BinarySymbolGenerator, SymbolGenerator, sum_poly
            from amplify import Solver
            from amplify.client import FixstarsClient
        except Exception as e:
            raise RuntimeError(
                "Amplify SDK is not installed. Install with `pip install amplify`."
            ) from e

        # Determine the size of the problem (max index in Q)
        max_index = -1
        for (i, j) in Q.keys():
            max_index = max(max_index, i, j)
        num_variables = max_index + 1

        gen = BinarySymbolGenerator()
        x = gen.array(num_variables)

        # Build quadratic form: sum Q_ij x_i x_j (note: for i==j, it's linear term)
        expression = 0
        for (i, j), coeff in Q.items():
            if i == j:
                expression += coeff * x[i]
            else:
                expression += coeff * x[i] * x[j]

        client = FixstarsClient()
        client.token = self.token  # type: ignore[attr-defined]
        # Some Amplify SDK versions use parameters.time_limit_ms as timedelta
        try:
            client.parameters.time_limit_ms = timedelta(milliseconds=int(self.time_limit_ms))  # type: ignore[attr-defined]
        except Exception:
            # Fallback if API is slightly different
            client.parameters.timeout = int(max(1, self.time_limit_ms // 1000))

        solver = Solver(client)
        result = solver.solve(expression, num_reads=num_reads)

        samples = []
        for sol in result:
            # sol.values is a list of 0/1 values
            bitstring = {i: int(sol.values[i]) for i in range(num_variables)}
            energy = float(sol.value)
            samples.append(AnnealSample(bitstring=bitstring, energy=energy))
        return AnnealResult(samples=samples)


