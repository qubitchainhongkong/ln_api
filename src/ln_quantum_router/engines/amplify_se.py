from __future__ import annotations

from typing import Optional

from .base import AnnealingBackend, AnnealResult, AnnealSample
from ..qubo import QuboDict


class AmplifySEBackend(AnnealingBackend):
    """Stub for Fixstars Amplify Scheduling Engine (SE).

    The routing QUBO is not natively a scheduling formulation.
    This backend is a placeholder to show how to add another backend.
    If you have a mapping to SE's scheduling constraints, implement it here.
    """

    def __init__(self, token: Optional[str], time_limit_ms: int = 1000, solver_name: str = "Scheduling"):
        self.token = token
        self.time_limit_ms = time_limit_ms
        self.solver_name = solver_name

    def solve_qubo(self, Q: QuboDict, num_reads: int = 100, **kwargs) -> AnnealResult:
        raise NotImplementedError(
            "Amplify SE backend is not implemented yet. "
            "See docs/03_engine_abstraction_layer.md for guidance on extending."
        )


