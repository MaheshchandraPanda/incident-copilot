"""Command-line entry point.

Step 0 added `version` and `doctor`; step 1 adds `scenarios`.
Later steps add sub-commands (serve, ingest, eval, replay).
"""

from __future__ import annotations

import argparse
import platform
import sys
from collections.abc import Sequence
from pathlib import Path

from incident_copilot import __version__
from incident_copilot.scenarios import SCENARIO_DIR, load_all, validate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="incident-copilot",
        description="Incident Copilot command-line interface.",
    )
    subcommands = parser.add_subparsers(dest="command")
    subcommands.add_parser("version", help="Print the installed version.")
    subcommands.add_parser("doctor", help="Check that the local environment is ready.")
    scenarios_cmd = subcommands.add_parser("scenarios", help="List and check fault scenarios.")
    scenarios_cmd.add_argument(
        "--dir", type=Path, default=SCENARIO_DIR, help="Scenario folder (default: data/scenarios)."
    )
    return parser


def check_scenarios(directory: Path) -> int:
    """Print each scenario with its status and problems. Exit code 1 if any is invalid."""
    found = load_all(directory)
    if not found:
        print(f"[problem] no scenarios found in {directory}")
        return 1
    exit_code = 0
    for scenario in found:
        problems = validate(scenario)
        mark = "ok" if not problems else "problem"
        print(f"[{mark}] {scenario.id} {scenario.status:<8} {scenario.flag:<24} {scenario.title}")
        for problem in problems:
            print(f"        - {problem}")
        if problems:
            exit_code = 1
    return exit_code


def doctor() -> list[str]:
    """Return a list of problems with the local environment (empty means ready)."""
    problems: list[str] = []
    if sys.version_info[:2] != (3, 12):
        problems.append(
            f"Python 3.12 expected, found {platform.python_version()}. Run `uv sync` in the repo."
        )
    return problems


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "doctor":
        problems = doctor()
        if problems:
            for problem in problems:
                print(f"[problem] {problem}")
            return 1
        print(f"[ok] Incident Copilot {__version__} on Python {platform.python_version()}")
        return 0

    if args.command == "scenarios":
        return check_scenarios(args.dir)

    # Default and `version`: print the version.
    print(__version__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
