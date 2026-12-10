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

| schedule_id | workflow run_id | event | recorded_at (UTC) | conclusion |
| --- | --- | --- | --- | --- |
| `track07-daily-utc` | `48489637646` | `schedule` | 2026-12-10T06:43:16Z | success |
| `track07-daily-utc` | `48621056759` | `schedule` | 2026-12-10T18:50:52Z | success |
| `manual-or-other` | `48383992585` | `workflow_dispatch` | 2026-12-09T19:16:53Z | success |
| `manual-or-other` (failed smoke) | `48383356394` | `workflow_dispatch` | 2026-12-09 | failure (private repave checkout; fixed in follow-up) |

Scheduled runs are distinct from `workflow_dispatch`. Both successful schedule runs used the offline Mint path when `GOVERNANCE_AUDIT_TOKEN` is unset.

## Credential options (read-only, least privilege)

| Mechanism | Can read private `opsdevcode/repave` | Org/repo metadata for observe | Notes |
| --- | --- | --- | --- |
| Default `GITHUB_TOKEN` on `opsdevcode/.github` | No | This repo only | Sufficient for Mint compile + offline evidence. |
| `GOVERNANCE_AUDIT_TOKEN` (repo secret, shared with `governance-audit`) | Yes, when PAT or fine-grained token scoped | Yes, within token scope | **Not** a production runtime credential; audit/observe only. |
| Org-installed GitHub App | Yes, with `contents:read` on selected repos | Yes, with `metadata:read` | Preferred long-term; register installation on org + allowlist repave for observe checkout. Minimum: **Metadata: read**, **Contents: read** on governance/observe targets; no admin, no bypass, no workflow write. |

Do not reuse Dispatch/Repave runtime deploy tokens. Do not paste secret values into docs or artifacts.

Manual smoke after merge:

```bash
gh workflow run governance-observe-readonly.yml --repo opsdevcode/.github
gh run list --workflow governance-observe-readonly.yml --repo opsdevcode/.github --limit 5
```