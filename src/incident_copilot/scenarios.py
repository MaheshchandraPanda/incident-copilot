"""Fault scenarios: what was broken, what it looked like, and what the root cause was.

A scenario is a YAML file in `data/scenarios/` named `NNN-<short-name>.yaml`. Scenarios written
by hand in step 1 become the agent's test cases in steps 6-7: the agent must reach the same root
cause from the same telemetry.

This module only loads and checks scenario files. It deliberately uses plain dataclasses;
Pydantic arrives in step 2, when the service needs validated models.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import yaml

SCENARIO_DIR = Path("data/scenarios")
FILENAME_PATTERN = re.compile(r"^(?P<id>\d{3})-[a-z0-9-]+\.yaml$")
STATUSES = ("draft", "complete")
EVIDENCE_SOURCES = ("jaeger", "grafana", "prometheus", "logs", "flagd", "browser", "other")
MIN_EVIDENCE_WHEN_COMPLETE = 2


@dataclass(frozen=True)
class Evidence:
    source: str
    observation: str


@dataclass(frozen=True)
class Scenario:
    id: str
    title: str
    status: str
    flag: str
    variant: str
    symptoms: list[str] = field(default_factory=list[str])
    evidence: list[Evidence] = field(default_factory=list[Evidence])
    root_cause_service: str = ""
    root_cause_description: str = ""
    fix: str = ""
    path: Path | None = None


def _text(value: object) -> str:
    return "" if value is None else str(value).strip()


def _mapping(value: object) -> dict[str, Any]:
    return cast(dict[str, Any], value) if isinstance(value, dict) else {}


def _sequence(value: object) -> list[Any]:
    return cast(list[Any], value) if isinstance(value, list) else []


def parse_scenario(data: dict[str, Any], path: Path | None = None) -> Scenario:
    """Turn the YAML mapping of one scenario into a Scenario. Missing fields become empty."""
    fault = _mapping(data.get("fault"))
    root_cause = _mapping(data.get("root_cause"))
    evidence = [
        Evidence(source=_text(item.get("source")), observation=_text(item.get("observation")))
        for item in (_mapping(raw) for raw in _sequence(data.get("evidence")))
    ]
    return Scenario(
        id=_text(data.get("id")),
        title=_text(data.get("title")),
        status=_text(data.get("status")),
        flag=_text(fault.get("flag")),
        variant=_text(fault.get("variant")),
        symptoms=[_text(s) for s in _sequence(data.get("symptoms")) if _text(s)],
        evidence=evidence,
        root_cause_service=_text(root_cause.get("service")),
        root_cause_description=_text(root_cause.get("description")),
        fix=_text(data.get("fix")),
        path=path,
    )


def validate(scenario: Scenario) -> list[str]:
    """Return a list of problems; empty means the scenario is valid for its status."""
    problems: list[str] = []
    if not re.fullmatch(r"\d{3}", scenario.id):
        problems.append("id must be three digits, for example '001'")
    if scenario.path is not None:
        match = FILENAME_PATTERN.match(scenario.path.name)
        if match is None:
            problems.append("file name must look like 'NNN-short-name.yaml'")
        elif match.group("id") != scenario.id:
            problems.append(f"id '{scenario.id}' does not match file name prefix")
    if not scenario.title:
        problems.append("title is required")
    if scenario.status not in STATUSES:
        problems.append(f"status must be one of {', '.join(STATUSES)}")
    if not scenario.flag:
        problems.append("fault.flag is required")
    for item in scenario.evidence:
        if not item.source and not item.observation:
            continue  # an empty placeholder, as left by the template
        if item.source not in EVIDENCE_SOURCES:
            problems.append(f"evidence source '{item.source}' is not one of {EVIDENCE_SOURCES}")

    if scenario.status == "complete":
        if not scenario.symptoms:
            problems.append("a complete scenario needs at least one symptom")
        if len([e for e in scenario.evidence if e.observation]) < MIN_EVIDENCE_WHEN_COMPLETE:
            needed = MIN_EVIDENCE_WHEN_COMPLETE
            problems.append(f"a complete scenario needs at least {needed} pieces of evidence")
        if not scenario.root_cause_service or not scenario.root_cause_description:
            problems.append("a complete scenario needs root_cause.service and .description")
        if not scenario.fix:
            problems.append("a complete scenario needs a fix")
    return problems


def load_scenario(path: Path) -> Scenario:
    raw: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"{path}: expected a YAML mapping at the top level")
    return parse_scenario(cast(dict[str, Any], raw), path=path)


def load_all(directory: Path = SCENARIO_DIR) -> list[Scenario]:
    """Load every scenario file in the directory, sorted by file name."""
    return [load_scenario(p) for p in sorted(directory.glob("[0-9][0-9][0-9]-*.yaml"))]
