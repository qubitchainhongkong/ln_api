from __future__ import annotations

import abc
from dataclasses import dataclass
from typing import Dict, List, Tuple

from ..qubo import QuboDict


@dataclass
class AnnealSample:
    bitstring: Dict[int, int]
    energy: float


@dataclass
class AnnealResult:
    samples: List[AnnealSample]

    def best(self) -> AnnealSample:
        return min(self.samples, key=lambda s: s.energy)


class AnnealingBackend(abc.ABC):
    @abc.abstractmethod
    def solve_qubo(
        self,
        Q: QuboDict,
        num_reads: int = 100,
        **kwargs
    ) -> AnnealResult:
        raise NotImplementedError


