# Step 1 — Meet the target system

**Milestone:** M0 Ready to build · **Your time:** about 4–6 hours

## Goal

Understand the shop the agent will investigate, the way an on-call engineer would: run it, read
its telemetry, break it on purpose, and find the cause by hand. Then write that investigation up
as **scenario 001**. Every reasoning step you take here is something the agent will have to do
automatically from step 5 onwards.

## Concepts in this step

1. **The three telemetry signals.**
   - *Traces* show one request travelling through many services, as a tree of *spans*.
   - *Metrics* are numbers over time: request rate, error rate, latency.
   - *Logs* are timestamped text events from one service.

   Each answers a different question: traces say *where*, metrics say *how much and since when*,
   logs say *what exactly happened*.
   Reading: [OpenTelemetry: Observability primer](https://opentelemetry.io/docs/concepts/observability-primer/).
2. **RED metrics.** For every service, watch **R**ate (requests per second), **E**rrors (failed
   requests per second) and **D**uration (latency). Most incidents show up first in one of these.
3. **Fault injection with feature flags.** The shop has built-in faults behind flags (served by
   *flagd*). Switching a flag on breaks one service in a known way, which gives us incidents with a
   known root cause: the raw material for testing the agent.
4. **Symptom vs root cause.** The service where users feel the problem (checkout fails) is often
   not where it starts. Investigation means following the evidence upstream to the origin.

## What was built in this step

| File | Purpose |
| --- | --- |
| `data/scenarios/_template.yaml` | Template for writing up a fault scenario |
| `data/scenarios/001-payment-failure.yaml` | Scenario 1, with the fault given and the rest for you to fill in |
| `data/scenarios/README.md` | Rules every scenario must meet |
| `src/incident_copilot/scenarios.py` | Loads scenario files and checks them |
| `incident-copilot scenarios` command | Lists scenarios and reports what's missing |
| `tests/test_scenarios.py` | Tests for loading and checking, including every scenario in the repo |

Get it with `git pull` inside `~/projects/incident-copilot`, then `uv sync`.

## Part A — Tour the shop (about 1 hour)

Start the shop if it isn't running (`cd ~/projects/opentelemetry-demo && make start`) and open
each tool in your Windows browser. A load generator sends simulated shoppers all the time, so
there's always fresh telemetry.

| Tool | URL | What to look at |
| --- | --- | --- |
| Web store | http://localhost:8080 | Browse products, add one to the cart, complete a checkout. You are the user |
| Jaeger | http://localhost:8080/jaeger/ui | Pick service `frontend`, click **Find Traces**, open one checkout trace. See how one click fans out into calls to cart, currency, shipping, payment, email and more |
| Grafana | http://localhost:8080/grafana/ | **Dashboards** → open the demo's dashboards. Find request rate, error rate and latency per service |
| Load generator | http://localhost:8080/loadgen/ | How many simulated users are running, and which pages they hit |
| Feature flags | http://localhost:8080/feature/ | The list of faults you can switch on |

While exploring, write down for yourself:

- Which services does a checkout touch, and in what order?
- What do the error rate and latency normally look like for `checkout` and `payment`?
  (You need a "normal" picture to recognise "broken".)

## Part B — Break it and diagnose it (about 2 hours)

**Act as if you don't know the cause.** Note the time, then:

1. At http://localhost:8080/feature/, set **`paymentFailure`** to **`50%`** and save.
   (If your copy of the demo names flags differently, use the payment-failure flag it shows.)
2. Wait 2–3 minutes for the load generator to produce traffic.
3. Investigate as an on-call engineer would, and note each clue in `001-payment-failure.yaml`:
   - **User view:** try checking out in the web store several times. What happens?
   - **Metrics:** in Grafana, which service's error rate went up first? Did latency change?
   - **Traces:** in Jaeger, search for traces with errors (in **Tags**, enter `error=true`).
     Open one. Which span is red? Which service owns it? What does its error say?
   - **Logs:** in Ubuntu, `docker logs payment --tail 50` and `docker logs checkout --tail 50`.
     Do the messages agree with the trace?
4. Decide the root cause: which service, and why. Check it explains every symptom you saw.
5. **Revert:** set `paymentFailure` back to `off`. Confirm the error rate falls again.
6. Finish `data/scenarios/001-payment-failure.yaml`: symptoms, at least two pieces of evidence
   from different sources, root cause, fix, minutes taken, and the path you followed.
   Set `status: complete`.
7. Check it:

   ```bash
   cd ~/projects/incident-copilot
   uv run python -m incident_copilot scenarios
   uv run python -m pytest
   ```

   `scenarios` prints `[ok] 001 complete …` when nothing is missing, or lists what is.

Commit your scenario on a branch and push it, or paste it to Claude to review and commit.

## What you should see

- The web store, Jaeger, Grafana, the load generator and the feature-flag page all open.
- With the flag on: some checkouts fail, and errors show up in traces and dashboards.
- With the flag off: errors return to their normal level within a few minutes.
- `uv run python -m incident_copilot scenarios` reports `[ok] 001 complete`.

## Break it (30 minutes)

1. **A second fault, no hints.** Pick a flag you haven't used, for example
   `recommendationCacheFailure` or `productCatalogFailure`, and switch it on. Diagnose it the same
   way, then write it up as `data/scenarios/002-<short-name>.yaml` (copy `_template.yaml`).
2. **An invalid scenario.** In your scenario, change `status` to `finished`, or `id` to `1`. Run
   `uv run python -m incident_copilot scenarios` and read what it reports. Undo the change.
3. **A false alarm.** With every flag off, look for "errors" in Jaeger anyway. Are there any? Why
   does this matter for an agent that must not raise false alarms?

## Checkpoint questions

1. In your own words: what does a trace tell you that metrics can't, and the other way round?
2. Where did users feel the payment fault, and where did it originate? Why are they different?
3. Which single piece of evidence convinced you of the root cause? Could it have misled you?
4. What would an agent need, as tools, to repeat your investigation without a browser?
5. Why do we write the root cause down *before* building the agent?

## Done when

- [ ] All five URLs open, and you've followed one checkout trace end to end
- [ ] `paymentFailure` was diagnosed by hand, then switched off again
- [ ] `001-payment-failure.yaml` is `complete` and `scenarios` reports `[ok]`
- [ ] You've answered the checkpoint questions

**This completes milestone M0.** Next is M1, the walking skeleton: step 2 builds the service
foundation the agent will live in.
