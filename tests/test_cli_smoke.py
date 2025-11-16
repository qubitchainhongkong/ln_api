from __future__ import annotations

import json
from typer.testing import CliRunner

from ln_quantum_router.cli import app
from ln_quantum_router.graph import generate_random_graph


runner = CliRunner()


def test_cli_list_backends():
    result = runner.invoke(app, ["list-backends"])
    assert result.exit_code == 0
    assert "amplify_ae" in result.stdout


def test_cli_demo_mock_da(monkeypatch):
    # Force DA mock mode by selecting DA without creds
    result = runner.invoke(app, ["demo", "--backend", "fujitsu_da"])
    assert result.exit_code == 0
    assert "Quantum-inspired result:" in result.stdout


