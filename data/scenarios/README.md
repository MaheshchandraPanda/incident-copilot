# Fault scenarios

Each file describes one fault injected into the demo shop: how to cause it, what it looks like,
and its root cause. They are written by hand first (step 1), then recorded as replayable
telemetry (step 6), and become the test cases the agent is scored on (step 7).

| File | Purpose |
| --- | --- |
| `_template.yaml` | Copy this to start a new scenario |
| `NNN-short-name.yaml` | One scenario; `NNN` is a three-digit number |

Rules (checked by `uv run python -m incident_copilot scenarios` and by the test suite):

- `id` is three digits and matches the file name prefix.
- `status` is `draft` or `complete`; `fault.flag` is always required.
- A `complete` scenario needs at least one symptom, two pieces of evidence, a root cause
  (service and description) and a fix.
- Evidence `source` is one of: `jaeger`, `grafana`, `prometheus`, `logs`, `flagd`, `browser`,
  `other`.
