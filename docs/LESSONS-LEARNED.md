# Lessons learned

Every issue, error or surprise met while building Incident Copilot: what happened, why, how it was
fixed, and how to avoid it next time. Updated at every step; newest entries at the bottom of each
milestone.

**Entry format:** ID · step · symptom (what we saw) · cause (why) · fix (what changed) ·
prevention (how to avoid it) · category.

Categories: `environment`, `tooling`, `ci`, `security`, `code`, `design`, `process`.

---

## M0 Ready to build

### L-001 · Step 0 · GitHub push refused from the build session

- **Symptom:** attaching the repository failed with "link your GitHub account"; after linking, pushes
  still failed with HTTP 403.
- **Cause:** two separate permissions are needed: the claude.ai account must be linked to GitHub,
  *and* the Claude GitHub App must be installed on the repository.
- **Fix:** linked GitHub in claude.ai settings, then installed the Claude GitHub App with access to
  `incident-copilot` only.
- **Prevention:** grant both at project start; give the app access to selected repositories only.
- **Category:** process

### L-002 · Step 0 · First CI run failed in the secret scan

- **Symptom:** lint, type checks and tests passed, but the `gitleaks` job failed with
  "leaks found: 1" in `docs/steps/00-dev-environment.md`.
- **Cause:** the "break it" exercise contained a realistic-looking fake API key
  (`OPENAI_API_KEY=sk-proj-…`). Secret scanners can't tell fake from real by design; a key-shaped,
  high-entropy string is treated as a leak.
- **Fix:** the exercise now generates its fake key at run time (`openssl rand`), and
  `.gitleaksignore` lists the fingerprint of the old fake key in the first commit (PR #1).
- **Prevention:** never write key-shaped strings into code, docs or tests. Use obviously fake
  placeholders such as `<your-key>`, or generate values at run time. Add any unavoidable false
  positive to `.gitleaksignore` with a comment.
- **Category:** security

### L-003 · Step 0 · CI warned that actions run on deprecated Node.js 20

- **Symptom:** CI annotations: "Node.js 20 is deprecated … forced to run on Node.js 24" for
  `actions/checkout@v4`, `astral-sh/setup-uv@v6` and `gitleaks/gitleaks-action@v2`.
- **Cause:** older major versions of these actions target Node.js 20, which GitHub runners are
  retiring.
- **Fix:** moved to `actions/checkout@v7`, `astral-sh/setup-uv@v7` and `gitleaks/gitleaks-action@v3`
  (PR #1).
- **Prevention:** check the newest major tag before adding an action
  (`git ls-remote --tags https://github.com/<owner>/<action>`); revisit warnings in the CI summary
  at every milestone.
- **Category:** ci

### L-004 · Step 0 · `uv run pytest` blocked on Windows by Application Control

- **Symptom:** `uv run pytest` failed with "failed to spawn … An Application Control policy has
  blocked this file (os error 4551)". `uv run python -m pytest` worked.
- **Cause:** `uv sync` creates small launcher programs (`pytest.exe`, `ruff.exe`,
  `incident-copilot.exe`) in `.venv\Scripts`. Windows Application Control (for example Smart App
  Control or an organization's WDAC policy) blocks unsigned executables it doesn't recognise.
  `python.exe` itself is signed and allowed, so running a tool as a module through it
  (`python -m <tool>`) avoids the blocked launcher. Error 4551 is Windows' code for this block.
  This also shows the commands were run in native Windows, not inside WSL2, where these policies
  don't apply.
- **Fix:** all documented commands now use the launcher-free form, which works everywhere:
  `uv run python -m pytest`, `uv run python -m ruff …`, `uv run python -m pyright`,
  `uv run python -m incident_copilot doctor`. Added `src/incident_copilot/__main__.py` so the CLI
  runs as a module, with a test for it.
- **Still open:** the pre-commit hooks in `.pre-commit-config.yaml` still call `uv run ruff` and
  `uv run pyright` through their launchers, so on native Windows a commit may be blocked the same
  way. The build session is not allowed to edit that file, because it runs commands on every
  commit. Either work inside WSL2, or change the three `entry:` lines by hand to
  `uv run python -m ruff format`, `uv run python -m ruff check --fix` and
  `uv run python -m pyright`.
- **Prevention:** prefer `python -m <tool>` in docs, scripts and hooks. Work inside WSL2 for later
  steps: Docker, the demo shop and Linux tooling behave more predictably there. If staying on
  native Windows, expect other `.exe` launchers to be blocked and use the module form.
- **Category:** environment

### L-005 · Step 1 (setup) · WSL2 can't start: virtualization disabled

- **Symptom:** no Ubuntu terminal available, and Docker Desktop doesn't show the WSL integration
  options. `wsl --status` reported: "WSL2 is unable to start since virtualization is not enabled on
  this machine", and `wsl -l -v` reported no installed distributions.
- **Cause:** two prerequisites were missing: CPU virtualization (Intel VT-x or AMD-V/SVM) was turned
  off in the firmware (BIOS/UEFI), and the Windows "Virtual Machine Platform" component wasn't
  enabled. Docker Desktop needs virtualization too, whether it uses WSL2 or Hyper-V, so Docker
  can't run either until this is fixed.
- **Fix:** turn on virtualization in the firmware settings; enable the component with
  `wsl --install --no-distribution` (PowerShell as administrator); restart; then install Ubuntu
  with `wsl --install -d Ubuntu`.
- **Prevention:** check before installing tools: Task Manager → Performance → CPU should show
  "Virtualization: Enabled", and `wsl --status` should show no errors. On a company-managed
  laptop, firmware settings may be locked; ask IT to enable virtualization and WSL2.
- **Category:** environment

### L-006 · Step 1 (setup) · `docker run` says "permission denied" on docker.sock

- **Symptom:** inside Ubuntu, `docker compose version` worked (v5.8.1), but
  `docker run --rm hello-world` failed with "permission denied while trying to connect to the
  docker API at unix:///var/run/docker.sock".
- **Cause:** the Docker socket only accepts members of the `docker` group, and the Ubuntu user
  wasn't in it. Version commands don't touch the socket, which is why they worked.
- **Fix:** enabled Ubuntu under Docker Desktop → Settings → Resources → WSL integration; ran
  `sudo groupadd -f docker` and `sudo usermod -aG docker $USER`; ran `wsl --shutdown` in
  PowerShell so the new group applies; reopened Ubuntu. `docker run --rm hello-world` then worked.
- **Prevention:** after enabling WSL integration, check `groups` includes `docker`. Don't work
  around it with `sudo docker …`: files created that way are owned by root and cause later
  permission errors.
- **Category:** environment

### L-007 · Step 1 · Demo shop won't start: "dependency failed to start: container kafka is unhealthy"

- **Symptom:** `make start` pulled all images and started some services, then stopped with
  "dependency failed to start: container kafka is unhealthy". Checkout, ad, recommendation,
  frontend and frontend-proxy never started, so none of the `localhost:8080` URLs opened.
  Running `make start` again failed the same way.
- **Cause:** Kafka's health check allows about 60 seconds (`start_period: 10s`, then 10 retries
  5 seconds apart). On this laptop Kafka, a Java service with a monitoring agent and a 400 MB heap,
  needs longer to become ready. It did become healthy shortly after (its later health checks all
  passed), but by then Compose had given up. A second `make start` didn't help because it uses
  `--force-recreate`, which rebuilds Kafka from scratch every time.
- **Fix:** added a local override to `compose.extras.yaml` in the demo folder, the file the demo
  provides for local changes and always loads last:
  ```yaml
  services:
    kafka:
      healthcheck:
        start_period: 120s
        retries: 30
  ```
  `make start` then completed and all URLs opened.
- **Prevention:** on a laptop, add this override before the first `make start` (now part 7 of the
  starter guide). To diagnose, `docker inspect kafka --format '{{json .State.Health.Log}}'` shows
  whether checks are failing or the service was just slow.
- **Category:** environment

### L-008 · Step 1 · "mapping key 'services' already defined" after editing compose.extras.yaml

- **Symptom:** after adding the Kafka override, `make start` failed with
  `yaml: construct errors: line 34: mapping key "services" already defined at line 28`.
- **Cause:** the `cat >> compose.extras.yaml <<'EOF' … EOF` command was run twice, so the block
  (including its `services:` key) was appended twice. YAML doesn't allow the same key twice at
  the same level. A first guess blamed a different demo version; checking the restored file
  showed it had no `services:` line, which pointed to the double append.
- **Fix:** restored the original with `git checkout -- compose.extras.yaml`, appended the block
  once, and checked with `grep -c '^services:' compose.extras.yaml` (must print 1).
- **Prevention:** commands that append (`>>`) are not safe to repeat; check the result straight
  after (`grep -c`, `tail`). Before giving edit commands for a file in another repository, look at
  the user's actual copy first rather than an assumed version.
- **Category:** process

### L-009 · Step 1 · A nested heredoc cut a build script short

- **Symptom:** a script that edited several files stopped part-way with a Python syntax error,
  and the shell then tried to run the rest of the text as commands.
- **Cause:** the script used `<<'EOF'` for an outer heredoc while the text inside also contained
  a line `EOF` (an example command for the guide). The shell ended the outer heredoc at the inner
  `EOF`.
- **Fix:** checked `git status` (only the intended file had changed, no stray files), then made
  the remaining edits with a file-editing tool instead.
- **Prevention:** use distinct heredoc markers (`PYEOF`, `MDEOF`) whenever the content may contain
  `EOF`; check `git status` after any scripted multi-file edit.
- **Category:** process
