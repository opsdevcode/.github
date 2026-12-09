# OpsDevCode governance

## Operating model (2026-12-07)

Single-founder, single-human-maintainer organization. The founder is the sole
human engineer, administrator, operator, and decision authority. No second
independent human reviewer exists.

Automation may implement routine engineering under auditable founder policy.
Automation must not be treated as independent human approval.

## Founder governance profile (active)

**Intent:** Strong technical gates without impossible human quorum.

### Required (unchanged)

- Pull-request-based changes to default branches
- Repository rulesets on `main` (no direct push, no force-push, no branch delete)
- Mandatory CI status checks per repository ruleset
- Security workflows (CodeQL, dependency review, etc.) where configured
- Promotion validation (`promotion-gate`, provenance, registry verify) on infra
- Squash merge history on governed repos
- Production deploy workflows remain separately authorized and may stay disabled

### Removed / relaxed (founder-authorized)

- `require_extra_approval_for_unattributed_changes` on repository `main` rulesets
- Mandatory `required_approving_review_count` > 0 (e.g. archived `cloudopt` unchanged)
- Mandatory CODEOWNERS *approval* (CODEOWNERS files may remain as documentation)

### Founder authorization boundaries

| Action | Founder | Automation | Requires separate deploy authorization |
| --- | --- | --- | --- |
| Merge PR after green CI | Yes | No (unless explicitly delegated) | No |
| Change governance / rulesets | Yes | No | N/A |
| Promotion PR merge (intent) | Yes | No | Recommended recorded authorization |
| `deploy-*` / cluster apply | Yes | Only via approved workflows when enabled | **Yes** |
| Secrets Manager credential create/rotate | Yes | No | Yes for production trust material |

### Rollback

Before images: `/tmp/opsdevcode-governance-backup/{repo}-{ruleset_id}.before.json`

Restore with GitHub Rulesets UI or `PUT /repos/opsdevcode/{repo}/rulesets/{id}` using the saved JSON (`rules` + `conditions` + `enforcement`).

## Team profile (documented, inactive)

Activate only when a second human maintainer joins.

- `required_approving_review_count` ≥ 1 on default branch
- `require_code_owner_review` where CODEOWNERS is staffed
- Optional `require_extra_approval_for_unattributed_changes`
- Role separation: deploy approvers distinct from day-to-day merge approvers

## Organization ruleset desired state

Machine-readable target for universal structural inheritance:
[`org-ruleset-desired-state.v1.json`](org-ruleset-desired-state.v1.json).

Covers pull request required, no force-push, no default-branch deletion, no
blanket admin bypass, archived-repo handling, and compatibility with
repository rulesets and release automation. **Verification only** in git;
live org ruleset apply requires a separate privileged path (see
`live_apply_policy` in that file). Repo-level
`scripts/apply-github-governance.py --apply` does not create org rulesets.

## Enterprise profile (documented, inactive)

Activate for contractual separation-of-duties.

- Configurable approval authorities via organization rulesets
- Environment protection on production deployment targets
- Audit export and compliance check mapping per contract

## Transition criteria

| From | To | Trigger |
| --- | --- | --- |
| Founder | Team | Second human maintainer + staffed CODEOWNERS |
| Team | Enterprise | Contractual SoD or external audit requirement |
| Any | Prior | Restore ruleset JSON from backup; founder sign-off |

## CI required check inventory (Track 06)

First-class repository required status check contexts, preserved ruleset
parameters, and profile baselines:

- [`ci-required-check-inventory.md`](./ci-required-check-inventory.md)
- [`ci-required-check-evidence.json`](./ci-required-check-evidence.json)
- [`../../profiles/required-check-contexts.v1.json`](../../profiles/required-check-contexts.v1.json)

Offline validation: `python3 scripts/github_governance_audit.py --validate`.

## Repave family remediation (Track 04)

Inventory and phased plan for `repave`, `repave-operator`, `repave-cli`, and
`repave-corpus` rulesets and release workflows (read-only `gh api` evidence):

- [`repave-family-remediation-plan.md`](./repave-family-remediation-plan.md)
- [`repave-family-ruleset-evidence.json`](./repave-family-ruleset-evidence.json)