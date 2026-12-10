# Step 0 — Dev environment and repo

**Milestone:** M0 Ready to build · **Your time:** about 2–4 hours (most of it one-time installs)

## Goal

Get an environment where `uv sync` builds the project, the tests pass, and every push runs the same
checks in GitHub Actions. Everything later depends on this being boring and reliable.

## Concepts in this step

1. **Reproducible environments.** `pyproject.toml` declares what the project needs; `uv.lock` pins
   the exact versions. Anyone (or any CI runner) running `uv sync` gets the same environment.
   Reading: [uv: Working on projects](https://docs.astral.sh/uv/guides/projects/).
2. **Quality gates.** Formatting, linting, type-checking and tests run automatically: locally through
   pre-commit, remotely through CI. A change that fails a gate never reaches `main`.
   Reading: [GitHub Actions: Understanding workflows](https://docs.github.com/en/actions/about-github-actions/understanding-github-actions).
3. **Secret hygiene from day one.** `.env` is git-ignored and gitleaks scans every push, because a
   leaked API key in a public repo can be abused within minutes.

## What was built

| File | Purpose |
| --- | --- |
| `pyproject.toml` | Project metadata, dependencies, and settings for ruff, pyright and pytest |
| `src/incident_copilot/cli.py` | A tiny CLI with `version` and `doctor` commands |
| `tests/test_cli.py` | Four tests, including one that fakes the Python version |
| `.pre-commit-config.yaml` | Checks that run before every commit |
| `.github/workflows/ci.yml` | CI: format check, lint, type-check, tests with coverage, secret scan |
| `AGENTS.md` | Rules every change must follow |
| `docs/PROGRESS.md`, `docs/adr/` | Where the build is, and why decisions were made |

Why a `src/` layout? Tests run against the installed package rather than loose files, which catches
packaging mistakes early.

## Run it (Windows)

### One-time setup

1. **WSL2 with Ubuntu.** In PowerShell as administrator: `wsl --install -d Ubuntu`, then restart and
   create your Linux user when prompted. Check with `wsl -l -v` (Ubuntu should show version 2).
2. **WSL2 memory.** Create `C:\Users\<you>\.wslconfig` with:
   ```ini
   [wsl2]
   memory=10GB
   processors=4
   ```
   Then run `wsl --shutdown` in PowerShell and reopen Ubuntu. This leaves Windows about 6 GB.
3. **Docker Desktop.** Install it, and in Settings → Resources → WSL integration, enable Ubuntu.
   Check inside Ubuntu: `docker run --rm hello-world`.
4. **Git identity** (inside Ubuntu):
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```
5. **uv** (inside Ubuntu): `curl -LsSf https://astral.sh/uv/install.sh | sh`, then open a new terminal.
6. **Editor (optional).** VS Code with the "WSL" extension; run `code .` from inside the repo.

> **Windows note.** If you run these commands in PowerShell instead of WSL2, Windows Application
> Control may block the `.exe` launchers that `uv` creates (error 4551). That's why every command
> here uses the `python -m` form. See L-004 in `docs/LESSONS-LEARNED.md`.

### Every time

```bash
cd ~
git clone https://github.com/<your-user>/incident-copilot.git   # first time only
cd incident-copilot
uv sync
uv run python -m incident_copilot doctor
uv run python -m pytest
uv run python -m pre_commit install   # first time only
```

## What you should see

- `doctor` prints `[ok] Incident Copilot 0.0.1 on Python 3.12.x`.
- `pytest` reports `4 passed`.
- On GitHub, the **Actions** tab shows a green CI run for the latest commit.

## Break it (10 minutes)

Do each, observe, then undo with `git checkout -- .`:

1. **A failing test.** In `tests/test_cli.py`, change `assert exit_code == 0` to `== 1` in
   `test_version_command_prints_version`. Run `uv run python -m pytest`. Read how pytest shows the failure.
2. **A type error.** In `cli.py`, change `def doctor() -> list[str]:` to return `-> list[int]`.
   Run `uv run python -m pyright`. Notice it catches the mismatch without running anything.
3. **A leaked secret.** Generate a fake key file with
   `echo "OPENAI_API_KEY=sk-proj-$(openssl rand -hex 24)" > oops.txt`, then
   `git add oops.txt` and `git commit -m test`. The local `detect-private-key` hook only looks for
   private-key blocks, so it lets this through. Then scan it the way CI does:
   `docker run --rm -v "$PWD:/repo" zricethezav/gitleaks:latest git /repo --log-opts="-1"`.
   It reports the leak. Undo with `git reset --hard HEAD~1`; never push it.
   (This repo's own first CI run failed for exactly this reason: an earlier version of this
   exercise had a realistic-looking fake key written into this guide.)

## Checkpoint questions

Answer these in your own words; we'll go through them together.

1. What is the difference between `pyproject.toml` and `uv.lock`, and why commit both?
2. Why do the same checks run in pre-commit *and* in CI?
3. What does strict type-checking buy us once models start returning structured data?
4. Why is the code under `src/incident_copilot/` instead of the repo root?
5. If a secret were pushed by accident, why is deleting it in a new commit not enough?

## Done when

- [ ] `uv run python -m incident_copilot doctor` prints `[ok]` on your laptop
- [ ] `uv run python -m pytest` passes on your laptop
- [ ] CI is green on GitHub
- [ ] You've answered the checkpoint questions
