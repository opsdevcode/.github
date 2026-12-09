# Continuous governance observe (read-only, Track 07)

Workflow: [`.github/workflows/governance-observe-readonly.yml`](../../.github/workflows/governance-observe-readonly.yml)

## What runs

1. **Mint** — `mint check` and `mint compile --locked` on `opsdevcode/specmint-language` project `examples/projects/repository-governance`.
2. **Repave** — `repave_engine.org_governance` observe + plan via [`scripts/evaluate_org_governance.py`](../../scripts/evaluate_org_governance.py), or `repave/scripts/evaluate_org_governance.py` when that path exists upstream.
3. **Profile audit** — existing read-only [`github_governance_audit.py`](../../scripts/github_governance_audit.py) JSON bundled in the artifact when credentials allow.

No apply scripts, no ruleset mutations, no organization writes.

## Credentials

Uses repository secret `GOVERNANCE_AUDIT_TOKEN` (same as `governance-audit`). When unset, the job still compiles Mint and writes offline evidence.

## Schedule triggers (two)

| schedule_id | cron (UTC) | intent |
| --- | --- | --- |
| `track07-daily-utc` | `23 6 * * *` | Daily structural observe |
| `track07-midweek-utc` | `47 18 * * 1,4` | Monday / Thursday spot check |

`workflow_dispatch` is available for manual reruns with optional `specmint_ref` and `repave_ref`.

## Artifact and run IDs

Each run uploads artifact `governance-observe-<run_id>` containing:

- `manifest.json` — run metadata (`workflow_run_id`, `schedule_id`, `schedule_cron`, counts)
- `schedule-triggers.json` — trigger catalog + this run’s ids
- `mint-ir.json`, `mint-check.txt`
- `requirements.json`, `observation.json`, `plan.json` (live mode)
- `github-governance-audit.json` (live mode)

Document schedule demonstration runs here after the workflow is on `main`:

| schedule_id | workflow run_id | recorded_at (UTC) |
| --- | --- | --- |
| `track07-daily-utc` | _(pending first cron at 06:23 UTC)_ | |
| `track07-midweek-utc` | _(pending first cron Mon/Thu 18:47 UTC)_ | |
| `manual-or-other` (dispatch smoke) | `48383141462` | 2026-12-09 (failed: invalid upload-artifact pin; fixed in follow-up) |

Manual smoke after merge:

```bash
gh workflow run governance-observe-readonly.yml --repo opsdevcode/.github
gh run list --workflow governance-observe-readonly.yml --repo opsdevcode/.github --limit 5
```