"""Step 1 tests: scenario files load, and validation catches incomplete or malformed ones."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from incident_copilot.scenarios import (
    SCENARIO_DIR,
    load_all,
    load_scenario,
    parse_scenario,
    validate,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def complete_data() -> dict[str, Any]:
    return {
        "id": "001",
        "title": "Payment failures",
        "status": "complete",
        "fault": {"flag": "paymentFailure", "variant": "50%"},
        "symptoms": ["Checkout fails for some orders"],
        "evidence": [
            {"source": "jaeger", "observation": "payment spans have errors"},
            {"source": "grafana", "observation": "error rate rises for checkout"},
        ],
        "root_cause": {"service": "payment", "description": "charge requests fail"},
        "fix": "turn the flag off",
    }


def test_complete_scenario_is_valid() -> None:
    assert validate(parse_scenario(complete_data())) == []


def test_draft_scenario_only_needs_the_basics() -> None:
    data = {"id": "002", "title": "Draft", "status": "draft", "fault": {"flag": "adFailure"}}
    assert validate(parse_scenario(data)) == []


def test_complete_scenario_without_findings_is_rejected() -> None:
    data = complete_data()
    data["evidence"] = [{"source": "jaeger", "observation": "only one clue"}]
    data["root_cause"] = {}
    problems = validate(parse_scenario(data))
    assert any("evidence" in p for p in problems)
    assert any("root_cause" in p for p in problems)


def test_bad_id_status_and_source_are_reported() -> None:
    data = complete_data()
    data.update({"id": "1", "status": "finished"})
    data["evidence"][0]["source"] = "twitter"
    problems = validate(parse_scenario(data))
    assert any("three digits" in p for p in problems)
    assert any("status" in p for p in problems)
    assert any("twitter" in p for p in problems)


def test_file_name_must_match_id(tmp_path: Path) -> None:
    path = tmp_path / "007-payment.yaml"
    path.write_text("id: '001'\ntitle: x\nstatus: draft\nfault: {flag: f}\n", encoding="utf-8")
    problems = validate(load_scenario(path))
    assert any("does not match" in p for p in problems)


def test_every_scenario_in_the_repo_is_valid() -> None:
    scenarios = load_all(REPO_ROOT / SCENARIO_DIR)
    assert scenarios, "expected at least one scenario in data/scenarios/"
    for scenario in scenarios:
        assert validate(scenario) == [], f"{scenario.path}: {validate(scenario)}"


def test_empty_evidence_placeholders_are_allowed_in_a_draft() -> None:
    data = {
        "id": "003",
        "title": "Draft with blanks",
        "status": "draft",
        "fault": {"flag": "cartFailure"},
        "evidence": [{"source": "", "observation": ""}],
    }
    assert validate(parse_scenario(data)) == []
