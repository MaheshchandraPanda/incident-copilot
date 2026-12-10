# Rules for contributors and coding agents

These rules apply to every change in this repository, by humans or AI coding agents.

## How the project is built

- The project grows in numbered steps (see `docs/PROGRESS.md`). Each step lives on a branch named
  `step-NN-<short-name>`, is merged into `main` when CI is green, and has a guide in `docs/steps/`.
- A step introduces one concept cluster and must end with something that runs and is tested.
- Do not build ahead: add a library, service or abstraction only in the step that needs it.

## Code

- Python 3.12, managed with `uv`. Add dependencies with `uv add <package>` so `uv.lock` stays in sync.
- Type hints everywhere; `pyright` runs in strict mode and must pass.
- `ruff format` and `ruff check` must pass; line length 100.
- Every new behaviour gets a test. Tests must not call paid APIs unless marked and skipped by default.
- Keep modules small and named for what they do. Prefer plain functions and dataclasses or Pydantic
  models over class hierarchies.

## Safety

- Never commit secrets. Configuration comes from environment variables; `.env` is git-ignored.
- Anything that can change a running system must be read-only by default and require explicit
  approval once write actions exist (step 18).

## Documentation

- Update `docs/PROGRESS.md` at the end of every step.
- Record every issue, error or surprise in `docs/LESSONS-LEARNED.md` (symptom, cause, fix,
  prevention), under the milestone and step where it happened.
- Write commands in the launcher-free form (`uv run python -m <tool>`), which also works where
  Windows Application Control blocks `.exe` launchers.
- Record significant decisions as an ADR in `docs/adr/` (one page: context, decision, consequences).
