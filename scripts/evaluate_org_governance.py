#!/usr/bin/env python3
"""Read-only Mint + Repave org governance evaluation (observe and plan only)."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REQUIREMENTS = ROOT / "docs" / "governance" / "org-governance-requirements.v1.json"


def _load_requirements(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    schema = payload.get("schema")
    if schema != "opsdevcode.governance.requirements/v1":
        raise ValueError(f"unsupported requirements schema: {schema!r}")
    return payload


def _offline_evidence(*, evidence_dir: Path, requirements_path: Path) -> int:
    evidence_dir.mkdir(parents=True, exist_ok=True)
    requirements = _load_requirements(requirements_path)
    stamp = datetime.now(UTC).isoformat()
    manifest = {
        "schema": "opsdevcode.governance.observe-evidence/v1",
        "mode": "offline",
        "evaluated_at": stamp,
        "requirements_path": str(requirements_path.relative_to(ROOT)),
        "organization": requirements.get("organization"),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID", ""),
        "schedule_cron": os.environ.get("GOVERNANCE_OBSERVE_SCHEDULE", ""),
        "event_name": os.environ.get("GITHUB_EVENT_NAME", ""),
    }
    (evidence_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n",
        encoding="utf-8",
    )
    (evidence_dir / "requirements.json").write_text(
        json.dumps(requirements, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"offline evidence written to {evidence_dir}")
    return 0


@dataclass(frozen=True)
class _MappedGhProvider:
    resources: tuple[Any, ...]

    def list_repositories(self, organization: str) -> tuple[Any, ...]:
        del organization
        return self.resources


def _import_repave():
    try:
        from repave_engine.org_governance import (  # type: ignore[import-not-found]
            governance_observation_to_dict,
            governance_plan_to_dict,
            observe_org_governance,
            parse_governance_requirements,
            plan_org_governance,
        )
    except ImportError as exc:
        raise SystemExit(
            "repave_engine not on PYTHONPATH; checkout opsdevcode/repave/engine "
            "and set PYTHONPATH to engine/src"
        ) from exc
    return (
        governance_observation_to_dict,
        governance_plan_to_dict,
        observe_org_governance,
        parse_governance_requirements,
        plan_org_governance,
    )


def _load_audit_module():
    import importlib.util

    path = ROOT / "scripts" / "github_governance_audit.py"
    spec = importlib.util.spec_from_file_location("github_governance_audit", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load audit module from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _live_evaluate(*, evidence_dir: Path, requirements_path: Path) -> int:
    audit = _load_audit_module()

    (
        observation_to_dict,
        plan_to_dict,
        observe,
        parse_requirements,
        plan,
    ) = _import_repave()

    evidence_dir.mkdir(parents=True, exist_ok=True)
    requirements_payload = _load_requirements(requirements_path)
    requirements = parse_requirements(requirements_payload)

    mapping = audit.load_repos()
    org = str(mapping.get("organization") or requirements.organization)
    resources: list[Any] = []
    audit_errors: list[str] = []

    for item in mapping.get("repos") or []:
        full = str(item.get("repo") or "")
        if not full:
            continue
        short = full.split("/", 1)[-1]
        try:
            resources.append(_fetch_resource(full, short_name=short, audit=audit))
        except audit.AuditError as exc:
            audit_errors.append(f"{full}: {exc}")

    provider = _MappedGhProvider(resources=tuple(resources))
    observed_at = datetime.now(UTC).isoformat()
    observation = observe(provider, requirements, observed_at=observed_at)
    governance_plan = plan(requirements, observation)

    audit_json_path = evidence_dir / "github-governance-audit.json"
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "github_governance_audit.py"),
            "--json",
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=str(ROOT),
    )
    if proc.returncode in {0, 1} and proc.stdout.strip():
        audit_json_path.write_text(proc.stdout, encoding="utf-8")
    else:
        audit_json_path.write_text(
            json.dumps({"error": proc.stderr.strip() or "audit failed"}, indent=2) + "\n",
            encoding="utf-8",
        )

    manifest = {
        "schema": "opsdevcode.governance.observe-evidence/v1",
        "mode": "live",
        "evaluated_at": governance_plan.evaluated_at,
        "organization": org,
        "requirements_path": str(requirements_path.relative_to(ROOT)),
        "repository_count": len(resources),
        "audit_errors": audit_errors,
        "noncompliant_actions": sum(
            1 for action in governance_plan.actions if action.compliance == "noncompliant"
        ),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID", ""),
        "schedule_cron": os.environ.get("GOVERNANCE_OBSERVE_SCHEDULE", ""),
        "event_name": os.environ.get("GITHUB_EVENT_NAME", ""),
        "workflow_sha": os.environ.get("GITHUB_SHA", ""),
    }

    (evidence_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n",
        encoding="utf-8",
    )
    (evidence_dir / "requirements.json").write_text(
        json.dumps(requirements_payload, indent=2) + "\n",
        encoding="utf-8",
    )
    (evidence_dir / "observation.json").write_text(
        json.dumps(observation_to_dict(observation), indent=2) + "\n",
        encoding="utf-8",
    )
    (evidence_dir / "plan.json").write_text(
        json.dumps(plan_to_dict(governance_plan), indent=2) + "\n",
        encoding="utf-8",
    )

    if audit_errors:
        print("live observe completed with fetch errors:", file=sys.stderr)
        for line in audit_errors:
            print(f"  {line}", file=sys.stderr)
    print(f"evidence written to {evidence_dir}")
    return 1 if audit_errors else 0


def _fetch_resource(full_name: str, *, short_name: str, audit: Any) -> Any:
    from repave_engine.org_governance import GovernanceResource  # type: ignore[import-not-found]

    status, data = audit.gh_json(f"repos/{full_name}")
    if status == 404:
        return GovernanceResource(
            kind="repository",
            provider="github",
            id=full_name,
            name=short_name,
            default_branch="",
            rulesets=(),
            classic_protection={},
            unsupported=("repository",),
        )
    if status >= 400 or not isinstance(data, dict):
        raise audit.AuditError(f"GET repos/{full_name} HTTP {status}")
    default_branch = str(data.get("default_branch") or "main")

    rulesets: list[dict[str, Any]] = []
    unsupported: list[str] = []
    rs_status, rules = audit.gh_json(f"repos/{full_name}/rulesets")
    if rs_status == 404:
        unsupported.append("rulesets")
    elif rs_status != 200:
        raise audit.AuditError(f"GET repos/{full_name}/rulesets HTTP {rs_status}")
    else:
        for item in rules if isinstance(rules, list) else []:
            if not isinstance(item, dict):
                continue
            rid = item.get("id")
            if rid is None:
                continue
            st, detail = audit.gh_json(f"repos/{full_name}/rulesets/{rid}")
            if st == 200 and isinstance(detail, dict):
                rulesets.append(detail)

    prot_status, prot = audit.gh_json(
        f"repos/{full_name}/branches/{default_branch}/protection"
    )
    classic: dict[str, Any] = {}
    if prot_status == 200 and isinstance(prot, dict):
        classic = prot
    elif prot_status not in {200, 404}:
        unsupported.append("classic_protection")

    return GovernanceResource(
        kind="repository",
        provider="github",
        id=full_name,
        name=short_name,
        default_branch=default_branch,
        rulesets=tuple(rulesets),
        classic_protection=classic,
        unsupported=tuple(sorted(set(unsupported))),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--evidence-dir",
        type=Path,
        required=True,
        help="Directory for manifest, Mint output, observation, and plan JSON",
    )
    parser.add_argument(
        "--requirements",
        type=Path,
        default=DEFAULT_REQUIREMENTS,
        help="opsdevcode.governance.requirements/v1 document",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Validate requirements and write stub evidence (no GitHub, no Repave)",
    )
    args = parser.parse_args(argv)

    requirements_path = args.requirements if args.requirements.is_absolute() else ROOT / args.requirements
    if not requirements_path.is_file():
        print(f"missing requirements: {requirements_path}", file=sys.stderr)
        return 2

    if args.offline:
        return _offline_evidence(evidence_dir=args.evidence_dir, requirements_path=requirements_path)

    if sys.path[0] != str(ROOT):
        sys.path.insert(0, str(ROOT))
    return _live_evaluate(evidence_dir=args.evidence_dir, requirements_path=requirements_path)


if __name__ == "__main__":
    sys.exit(main())