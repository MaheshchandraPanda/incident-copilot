"""Step 0 tests: prove the package imports, the CLI runs, and the environment check works."""

from __future__ import annotations

import sys

import pytest

from incident_copilot import __version__, cli


def test_version_is_a_non_empty_string() -> None:
    assert isinstance(__version__, str)
    assert __version__


def test_version_command_prints_version(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = cli.main(["version"])
    assert exit_code == 0
    assert capsys.readouterr().out.strip() == __version__


def test_doctor_passes_on_python_312(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = cli.main(["doctor"])
    assert exit_code == 0
    assert "[ok]" in capsys.readouterr().out


def test_doctor_reports_wrong_python(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "version_info", (3, 11, 0, "final", 0))
    problems = cli.doctor()
    assert len(problems) == 1
    assert "Python 3.12 expected" in problems[0]


def test_scenarios_command_lists_repo_scenarios(capsys: pytest.CaptureFixture[str]) -> None:
    from pathlib import Path

    repo_scenarios = Path(__file__).resolve().parent.parent / "data" / "scenarios"
    exit_code = cli.main(["scenarios", "--dir", str(repo_scenarios)])
    out = capsys.readouterr().out
    assert exit_code == 0, out
    assert "001" in out
    assert "paymentFailure" in out


def test_scenarios_command_fails_on_empty_folder(
    tmp_path: object, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = cli.main(["scenarios", "--dir", str(tmp_path)])
    assert exit_code == 1
    assert "no scenarios found" in capsys.readouterr().out
