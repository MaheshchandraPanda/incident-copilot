"""Command-line entry point.

Step 0 keeps this tiny: it proves the package installs, imports and runs.
Later steps add sub-commands (serve, ingest, eval, replay).
"""

from __future__ import annotations

import argparse
import platform
import sys
from collections.abc import Sequence

from incident_copilot import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="incident-copilot",
        description="Incident Copilot command-line interface.",
    )
    subcommands = parser.add_subparsers(dest="command")
    subcommands.add_parser("version", help="Print the installed version.")
    subcommands.add_parser("doctor", help="Check that the local environment is ready.")
    return parser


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

    # Default and `version`: print the version.
    print(__version__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
