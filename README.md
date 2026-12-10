# Incident Copilot

An agentic AI copilot that investigates production incidents, explains the root cause with evidence,
and fixes known problems only after a human approves.

> **Status:** step 0 of 28 (dev environment and CI). The project is built in small, runnable steps,
> from a hand-written agent to a production-grade system. See [docs/PROGRESS.md](docs/PROGRESS.md).

## What it will do

1. Receive an alert from a microservices shop (the [OpenTelemetry Demo](https://opentelemetry.io/docs/demo/)).
2. Investigate traces, metrics and logs with tools, in parallel.
3. Explain the most likely root cause, citing the evidence.
4. Propose a fix, wait for human approval, apply it, and verify the shop is healthy again.
5. Answer engineers' and customers' questions through Copilot Chat.

## Quick start

You need **Windows with WSL2 (Ubuntu)**, **Docker Desktop** and **Git**. First-time setup on a
Windows laptop, including the demo shop, is in the
[starter guide](docs/setup/windows-wsl2-setup.md). Work inside WSL2, not in a Windows folder.

```bash
# inside WSL2 (Ubuntu)
curl -LsSf https://astral.sh/uv/install.sh | sh   # installs uv, the Python package manager
git clone https://github.com/<your-user>/incident-copilot.git
cd incident-copilot
uv sync                       # installs Python 3.12 and all dependencies into .venv
uv run python -m incident_copilot doctor
uv run python -m pytest
```

Expected: `[ok] Incident Copilot 0.0.1 on Python 3.12.x` and all tests passing.

## Repository layout (grows step by step)

```
src/incident_copilot/   application code
tests/                  automated tests
docs/setup/             starter guide for a new Windows laptop
docs/steps/             one guide per step: goal, concepts, commands, exercises
docs/adr/               architecture decision records (why things are the way they are)
docs/PROGRESS.md        where the build is and what comes next
.github/workflows/      CI: lint, type-check, tests, secret scan
```

## Development commands

| Task | Command |
| --- | --- |
| Install / update dependencies | `uv sync` |
| Run tests | `uv run python -m pytest` |
| Format code | `uv run python -m ruff format` |
| Lint | `uv run python -m ruff check` |
| Type-check | `uv run python -m pyright` |
| Enable pre-commit checks on every commit | `uv run python -m pre_commit install` |

## License

Not yet chosen; see [docs/PROGRESS.md](docs/PROGRESS.md). Until a license is added, all rights are
reserved by the repository owner.
