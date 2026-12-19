# Progress

The single place that says where the build is. Updated at the end of every step.

## Current position

- **Milestone:** M0 Ready to build
- **Step:** 1 — Meet the target system (code complete; owner diagnoses `paymentFailure` and completes scenario 001)
- **Next:** step 2 — Service foundation (milestone M1)

## Build path

| Milestone | Steps | Status |
| --- | --- | --- |
| M0 Ready to build | 0 Dev environment and repo · 1 Meet the target system | In progress |
| M1 Walking skeleton | 2 Service foundation · 3 First model call · 4 First tools over MCP · 5 First agent, hand-written | Not started |
| M2 Measure it | 6 Scenarios and replay · 7 Evals v1 | Not started |
| M3 Knowledge and Copilot Chat v1 | 8–14 | Not started |
| M4 Multi-agent | 15–17 | Not started |
| M5 Safe action (MVP) | 18–19 | Not started |
| M6 Secure and govern | 20–21 | Not started |
| M7 Memory, personas and channels | 22–24 | Not started |
| M8 Production (v1.0) | 25–27 | Not started |

The full scope and reasoning are in the solution design document kept outside this repository.

## Step log

| Step | Date | Result |
| --- | --- | --- |
| 0 | 2026-12-09 | Repo skeleton, uv project, CLI with `doctor`, 4 tests, ruff, pyright (strict), pre-commit, CI with secret scan |
| 0 | 2026-12-10 | Pushed to GitHub; fixed the secret-scan failure and action versions (PR #1); launcher-free commands and `python -m incident_copilot` for Windows; lessons-learned log started (L-001 to L-004) |
| 1 (setup) | 2026-12-10 | Laptop prepared: virtualization, WSL2, Docker group, VS Code in WSL (L-005, L-006); starter guide `docs/setup/windows-wsl2-setup.md` |
| 1 | 2026-12-19 | Demo shop running after the Kafka health-check override (L-007, L-008); scenario format, `scenarios` command, draft scenario 001 (`paymentFailure`), step 1 guide; 14 tests |

Issues and fixes are recorded in [LESSONS-LEARNED.md](LESSONS-LEARNED.md).

## Open decisions

- **License.** The repository is public, and a commercial product may follow later. Options:
  keep "all rights reserved" for now (no license file), a permissive license (Apache-2.0), or a
  source-available license. Decide before inviting outside contributions.
