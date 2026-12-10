"""`python -m incident_copilot` must work: it is the launcher-free way to run the CLI."""

from __future__ import annotations

import subprocess
import sys

from incident_copilot import __version__


def test_python_dash_m_runs_the_cli() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "incident_copilot", "version"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == __version__
