from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional, Literal

from .engines.base import AnnealingBackend


BackendName = Literal["AMPLIFY_AE", "AMPLIFY_SE", "TOSHIBA_SQBM", "FUJITSU_DA"]


@dataclass
class AnnealingBackendConfig:
    """Configuration factory for annealing backends.

    Use `from_env` to construct from environment variables, then call `build()`
    to instantiate the concrete backend.
    """

    name: BackendName
    # Amplify AE/SE
    amplify_token: Optional[str] = None
    amplify_time_limit_ms: Optional[int] = None
    amplify_solver: Optional[str] = None
    # Toshiba SQBM
    sqbm_url: Optional[str] = None
    sqbm_timeout_sec: Optional[int] = None
    # Fujitsu DA
    da_base_url: Optional[str] = None
    da_api_key: Optional[str] = None
    da_timeout_sec: Optional[int] = None
    da_solve_path: Optional[str] = None

    @staticmethod
    def from_env(name: BackendName) -> "AnnealingBackendConfig":
        name = name.upper()  # type: ignore[assignment]
        if name == "AMPLIFY_AE":
            return AnnealingBackendConfig(
                name="AMPLIFY_AE",
                amplify_token=os.getenv("AMPLIFY_AE_TOKEN"),
                amplify_time_limit_ms=int(os.getenv("AMPLIFY_AE_TIME_LIMIT_MS", "1000")),
                amplify_solver=os.getenv("AMPLIFY_AE_SOLVER", "Constraint"),
            )
        if name == "AMPLIFY_SE":
            return AnnealingBackendConfig(
                name="AMPLIFY_SE",
                amplify_token=os.getenv("AMPLIFY_SE_TOKEN"),
                amplify_time_limit_ms=int(os.getenv("AMPLIFY_SE_TIME_LIMIT_MS", "1000")),
                amplify_solver=os.getenv("AMPLIFY_SE_SOLVER", "Scheduling"),
            )
        if name == "TOSHIBA_SQBM":
            return AnnealingBackendConfig(
                name="TOSHIBA_SQBM",
                sqbm_url=os.getenv("SQBM_ENDPOINT"),
                sqbm_timeout_sec=int(os.getenv("SQBM_TIMEOUT_SEC", "5")),
            )
        if name == "FUJITSU_DA":
            return AnnealingBackendConfig(
                name="FUJITSU_DA",
                da_base_url=os.getenv("DA_API_BASE_URL"),
                da_api_key=os.getenv("DA_API_KEY") or os.getenv("DA_API_TOKEN"),
                da_timeout_sec=int(os.getenv("DA_API_TIMEOUT_SEC", "10")),
                da_solve_path=os.getenv("DA_API_SOLVE_PATH", "/qubo/solve"),
            )
        raise ValueError(f"Unsupported backend name: {name}")

    def build(self) -> AnnealingBackend:
        if self.name == "AMPLIFY_AE":
            from .engines.amplify_ae import AmplifyAEBackend

            return AmplifyAEBackend(
                token=self.amplify_token,
                time_limit_ms=self.amplify_time_limit_ms or 1000,
                solver_name=self.amplify_solver or "Constraint",
            )
        if self.name == "AMPLIFY_SE":
            from .engines.amplify_se import AmplifySEBackend

            return AmplifySEBackend(
                token=self.amplify_token,
                time_limit_ms=self.amplify_time_limit_ms or 1000,
                solver_name=self.amplify_solver or "Scheduling",
            )
        if self.name == "TOSHIBA_SQBM":
            from .engines.toshiba_sqbm import ToshibaSQBMBackend

            return ToshibaSQBMBackend(
                url=self.sqbm_url, timeout_sec=self.sqbm_timeout_sec or 5
            )
        if self.name == "FUJITSU_DA":
            from .engines.fujitsu_da import FujitsuDABackend

            return FujitsuDABackend(
                base_url=self.da_base_url,
                api_key=self.da_api_key,
                timeout_sec=self.da_timeout_sec or 10,
                solve_path=self.da_solve_path or "/qubo/solve",
            )
        raise ValueError(f"Unsupported backend: {self.name}")


