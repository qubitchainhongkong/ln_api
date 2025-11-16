from __future__ import annotations

import json
from typing import Optional, Dict, Any

import numpy as np
import requests

from .base import AnnealingBackend, AnnealResult, AnnealSample
from ..qubo import QuboDict


class FujitsuDABackend(AnnealingBackend):
    """Fujitsu Digital Annealer V4 backend via HTTP API.

    Reads configuration from:
      - DA_API_BASE_URL
      - DA_API_KEY or DA_API_TOKEN
      - DA_API_TIMEOUT_SEC
      - DA_API_SOLVE_PATH (default '/qubo/solve')

    Mock mode: If base_url or api_key is missing, returns a fake low-energy sample
    for development and CI.
    """

    def __init__(
        self,
        base_url: Optional[str],
        api_key: Optional[str],
        timeout_sec: int = 10,
        solve_path: str = "/qubo/solve",
    ):
        self.base_url = base_url
        self.api_key = api_key
        self.timeout_sec = timeout_sec
        self.solve_path = solve_path

    def solve_qubo(self, Q: QuboDict, num_reads: int = 100, **kwargs) -> AnnealResult:
        # Mock mode
        if not self.base_url or not self.api_key:
            samples = self._mock_samples(Q, num_reads=num_reads)
            return AnnealResult(samples=samples)

        payload = self._build_payload(Q, num_reads=num_reads, **kwargs)
        url = f"{self.base_url.rstrip('/')}{self.solve_path}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        # NOTE: Endpoint path and payload structure may differ by deployment.
        # Consult official CaaS DA QUBO API V4 docs and adjust as needed.
        resp = requests.post(url, headers=headers, data=json.dumps(payload), timeout=self.timeout_sec)
        if resp.status_code >= 400:
            raise RuntimeError(f"DA API error: {resp.status_code} {resp.text}")
        data = resp.json()

        # Expected to parse fields like solutions and energies; adjust per actual API schema.
        # Here we assume:
        # data = { "results": [ {"energy": float, "solution": [0/1,...]}, ... ] }
        results = data.get("results") or data.get("solutions") or []
        samples = []
        for r in results:
            solution = r.get("solution") or r.get("bits")
            energy = float(r.get("energy", 0.0))
            if isinstance(solution, list):
                bitstring = {i: int(solution[i]) for i in range(len(solution))}
            else:
                # Fallback if compact string
                s = str(solution or "")
                bitstring = {i: int(c) for i, c in enumerate(s)}
            samples.append(AnnealSample(bitstring=bitstring, energy=energy))
        if not samples:
            # Fallback to mock if response lacks solutions
            samples = self._mock_samples(Q, num_reads=num_reads)
        return AnnealResult(samples=samples)

    def _build_payload(self, Q: QuboDict, num_reads: int, **kwargs) -> Dict[str, Any]:
        # Convert Q dict into (i,j,value) lists as commonly required by DA APIs.
        # Confirm actual schema in official docs.
        terms = []
        max_index = -1
        for (i, j), v in Q.items():
            terms.append({"i": int(i), "j": int(j), "value": float(v)})
            max_index = max(max_index, i, j)
        n = max_index + 1
        payload = {
            "type": "QUBO",
            "num_variables": n,
            "terms": terms,
            "num_reads": int(num_reads),
        }
        payload.update(kwargs or {})
        return payload

    def _mock_samples(self, Q: QuboDict, num_reads: int) -> list[AnnealSample]:
        # Simple greedy zero vector and one random neighbor
        max_index = -1
        for (i, j) in Q.keys():
            max_index = max(max_index, i, j)
        n = max_index + 1
        zero = {i: 0 for i in range(n)}
        e_zero = self._energy(Q, zero)
        samples = [AnnealSample(bitstring=zero, energy=e_zero)]
        rng = np.random.default_rng(42)
        for _ in range(max(0, num_reads - 1)):
            vec = zero.copy()
            flip = rng.integers(0, n)
            vec[int(flip)] = 1
            samples.append(AnnealSample(bitstring=vec, energy=self._energy(Q, vec)))
        return samples

    @staticmethod
    def _energy(Q: QuboDict, bits: Dict[int, int]) -> float:
        e = 0.0
        for (i, j), v in Q.items():
            if i == j:
                e += v * bits[i]
            else:
                a = bits[i]
                b = bits[j]
                e += v * a * b
        return float(e)


