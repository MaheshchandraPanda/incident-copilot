# Starter guide: Windows laptop setup (WSL2, Docker, VS Code, demo shop)

**Who this is for:** anyone setting up Incident Copilot on a Windows laptop for the first time.
**Time:** about 1–2 hours, plus downloads. Do it once.

Everything after part 3 runs **inside Ubuntu (WSL2)**, not in Windows PowerShell. The issues met
during the first real setup are linked as L-00x entries in [LESSONS-LEARNED.md](../LESSONS-LEARNED.md).

## What you need

| Item | Minimum |
| --- | --- |
| Windows | Windows 10 (recent build) or Windows 11 |
| RAM | 16 GB (the demo shop alone needs about 6 GB) |
| Free disk | 30 GB (the demo shop's images need about 14 GB) |
| CPU virtualization | Must be enabled in the firmware (part 1) |
| Admin rights | Needed for parts 1–3 |

## Where to run each part

| Part | Where |
| --- | --- |
| 1–3 | Windows: firmware settings, PowerShell as administrator, Docker Desktop |
| 4 | VS Code on Windows, then inside WSL |
| 5–7 | Ubuntu terminal (prompt looks like `yourname@PC-NAME:~$`) |

You're in the wrong place if the prompt starts with `PS C:\...`: that's Windows PowerShell.

---

## Part 1 — Turn on virtualization

WSL2 and Docker Desktop both need CPU virtualization (L-005).

1. Open **Task Manager** (`Ctrl+Shift+Esc`) → **Performance → CPU**, and look at
   **Virtualization** in the bottom-right corner. If it says **Enabled**, skip to part 2.
2. Otherwise: **Settings → System → Recovery → Advanced startup → Restart now**, then
   **Troubleshoot → Advanced options → UEFI Firmware Settings → Restart**.
3. In the firmware menu, enable **Intel Virtualization Technology (VT-x)** or, on AMD,
   **SVM Mode (AMD-V)**. It's usually under *Advanced*, *CPU Configuration* or *Security*.
   Save and exit (usually F10).
4. Check Task Manager again: **Virtualization: Enabled**.

On a company-managed laptop the firmware may be password-locked; ask IT to enable virtualization
and WSL2.

## Part 2 — Install WSL2 and Ubuntu

In **PowerShell as administrator**:

```powershell
wsl --install --no-distribution    # enables the "Virtual Machine Platform" component
```

**Restart Windows**, then in PowerShell as administrator again:

```powershell
wsl --install -d Ubuntu
```

Open **Ubuntu** from the Start menu and create a Linux username and password. Check in PowerShell:

```powershell
wsl --status     # no errors
wsl -l -v        # Ubuntu listed with VERSION 2
```

**Give WSL2 enough memory.** Create `C:\Users\<you>\.wslconfig` containing:

```ini
[wsl2]
memory=10GB
processors=4
```

Then run `wsl --shutdown` in PowerShell and reopen Ubuntu. This leaves about 6 GB for Windows.

## Part 3 — Docker Desktop connected to WSL2

1. Install or open **Docker Desktop**.
2. **Settings → General:** "Use the WSL 2 based engine" should be on (on some versions it's the
   only option and isn't shown).
3. **Settings → Resources → WSL integration:** switch **Ubuntu** on, then **Apply & Restart**.
   This list only appears once Ubuntu is installed (part 2).
4. In the **Ubuntu** terminal, let your user talk to Docker (L-006):

   ```bash
   sudo groupadd -f docker
   sudo usermod -aG docker $USER
   ```

   Then run `wsl --shutdown` in PowerShell and reopen Ubuntu.
5. Check in Ubuntu:

   ```bash
   groups                        # includes "docker"
   docker version
   docker compose version        # any version 2.0 or newer
   docker run --rm hello-world   # prints "Hello from Docker!"
   ```

Don't install a second Docker engine inside Ubuntu, and don't work around errors with
`sudo docker …`.

## Part 4 — VS Code connected to WSL2

1. In VS Code on Windows, install the **WSL** extension (Microsoft).
2. Either press `Ctrl+Shift+P` → **WSL: Connect to WSL**, or run `code .` from an Ubuntu terminal
   (one dot means "this folder"; two dots open the parent folder).
3. The first time, VS Code downloads a small server into Ubuntu. That's expected.
4. Check: the bottom-left corner shows **WSL: Ubuntu**, and new terminals show the Ubuntu prompt.
5. When asked, install the Python extension "in WSL".

## Part 5 — Tools inside Ubuntu

```bash
sudo apt update && sudo apt install -y git make curl unzip
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global core.autocrlf input        # keep Linux line endings
curl -LsSf https://astral.sh/uv/install.sh | sh
exec $SHELL                                     # reload so `uv` is found
uv --version
```

## Part 6 — Clone Incident Copilot

Keep projects in the Linux home folder (`~`), never under `/mnt/c/...`: Windows folders are much
slower from WSL2 and cause permission problems.

```bash
mkdir -p ~/projects && cd ~/projects
git clone https://github.com/MaheshchandraPanda/incident-copilot.git
cd incident-copilot
uv sync
uv run python -m incident_copilot doctor     # [ok] Incident Copilot … on Python 3.12.x
uv run python -m pytest                       # all tests pass
uv run python -m pre_commit install           # checks run on every commit
code .
```

The commands use the `uv run python -m <tool>` form, which also works where Windows Application
Control blocks `.exe` launchers (L-004).

## Part 7 — Run the demo shop

The [OpenTelemetry Demo](https://opentelemetry.io/docs/demo/docker-deployment/) is the online shop
Incident Copilot investigates.

```bash
cd ~/projects
git clone https://github.com/open-telemetry/opentelemetry-demo.git
cd opentelemetry-demo

# Give Kafka more time to start on a laptop (L-007). Run this block ONCE.
cat >> compose.extras.yaml <<'EOF'

# Local change (Incident Copilot, L-007): give Kafka more time to start on a laptop.
services:
  kafka:
    healthcheck:
      start_period: 120s
      retries: 30
EOF
grep -c '^services:' compose.extras.yaml   # must print 1 (L-008)

make start          # first run downloads many images: allow 10–20 minutes
docker compose ps   # services should show "running" or "healthy"
```

Open in the Windows browser:

| What | URL |
| --- | --- |
| Web store | http://localhost:8080 |
| Jaeger (traces) | http://localhost:8080/jaeger/ui |
| Grafana (dashboards) | http://localhost:8080/grafana/ |
| Load generator | http://localhost:8080/loadgen/ |
| Feature flags (fault injection) | http://localhost:8080/feature/ |

Stop it with `make stop` from the same folder; containers use memory until stopped.

**Which mode:** use full mode (`make start`, about 6 GB). Minimal mode (`make start-minimal`,
about 3 GB) leaves out the feature-flag screen that step 1 uses. Don't use plain
`docker compose up`: it starts the shop without the telemetry backends.

---

## Troubleshooting

| Symptom | Cause and fix | Lesson |
| --- | --- | --- |
| `uv run pytest` fails with "Application Control policy has blocked this file (os error 4551)" | Running in Windows, where unsigned `.exe` launchers are blocked. Use Ubuntu, or the `python -m` form | L-004 |
| No Ubuntu terminal; Docker Desktop has no WSL integration options | Virtualization off or Ubuntu not installed: parts 1–2 | L-005 |
| `wsl --status`: "virtualization is not enabled" | Part 1 | L-005 |
| `docker run`: "permission denied … docker.sock" | User not in the `docker` group: part 3, step 4 | L-006 |
| `docker: command not found` in Ubuntu | Docker Desktop not running, or WSL integration off for Ubuntu | — |
| Prompt shows `PS C:\...` | You're in Windows PowerShell; open the Ubuntu terminal (part 4) | — |
| Containers keep restarting; the PC slows down | Out of memory: check `docker stats`, close heavy apps, or use minimal mode | — |
| `uv sync` or `git` very slow | Project is under `/mnt/c`; clone again under `~/projects` | — |
| `make start`: "dependency failed to start: container kafka is unhealthy" | Kafka needs longer than its health check allows; add the override in part 7 | L-007 |
| `make start`: "mapping key 'services' already defined" | The override was appended twice; run `git checkout -- compose.extras.yaml`, then add it once | L-008 |

## Done when

- [ ] Task Manager shows **Virtualization: Enabled**
- [ ] `wsl -l -v` lists Ubuntu, version 2
- [ ] `docker run --rm hello-world` works inside Ubuntu without `sudo`
- [ ] VS Code shows **WSL: Ubuntu** in the bottom-left corner
- [ ] `uv run python -m pytest` passes inside Ubuntu
- [ ] The web store opens at http://localhost:8080
