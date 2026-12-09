# ADR 0002: Python tooling (uv, ruff, pyright, pytest)

- **Status:** accepted
- **Date:** 2026-12-09

## Context

The project needs reproducible environments on a Windows laptop (WSL2) and in CI, fast feedback,
and type safety for code that will pass structured data between models, tools and agents.

## Decision

- **uv** manages Python itself, dependencies and the lock file (`uv.lock`).
- **ruff** formats and lints (one fast tool instead of black, isort and flake8).
- **pyright** in strict mode checks types.
- **pytest** runs tests; coverage via pytest-cov.
- **pre-commit** runs the same checks locally before each commit; **GitHub Actions** runs them on
  every push and pull request, plus a gitleaks secret scan.
- Python is pinned to **3.12** for broad library compatibility.

## Consequences

- One command (`uv sync`) creates an identical environment everywhere.
- Strict typing slows the first steps slightly but catches errors early when Pydantic models and
  tool schemas arrive.
- Alternatives considered: Poetry (slower, separate Python management), mypy (slower, less strict
  defaults).
