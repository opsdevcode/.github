# CI required check inventory (Track 06)

Read-only inventory of **required status check contexts** on the default-branch ruleset
for each first-class repository. No ruleset mutation in this track.

## Artifacts

| File | Role |
| --- | --- |
| [`profiles/required-check-contexts.v1.json`](../../profiles/required-check-contexts.v1.json) | Canonical per-repo context list + preserved `required_status_checks` parameters |
| [`ci-required-check-evidence.json`](./ci-required-check-evidence.json) | Pinned `gh api` snapshot (contexts, strict policy flags, pull-request params) |
| [`repave-family-ruleset-evidence.json`](./repave-family-ruleset-evidence.json) | Repave satellites (`repave-operator`, `repave-cli`, `repave-corpus`) — Track 04 |

Profiles still use `required_checks: "any"` or `"none"` for audit classification
([`GOVERNANCE.md`](../../GOVERNANCE.md)); this inventory names the **live contexts**
that satisfy that gate per repo.

## Profile baselines

Union baselines (every mapped repo must include these contexts when Conventional
Commits CI runs):

| Profile | Baseline contexts | Typical additional contexts |
| --- | --- | --- |
| `product` | `semantic-pull-request`, `commitlint` | `test`, product jobs (Repave: legacy names — do not rename until migration) |
| `infra` | `semantic-pull-request`, `commitlint` | `check`, `promotion-gate` |
| `org-meta` | `validate`, `semantic-pull-request`, `commitlint` | — |
| `web` | `version`, `semantic-pull-request`, `commitlint` | site workflows (Quality, a11y, etc.) optional until required on ruleset |
| `docs` | `semantic-pull-request`, `commitlint` | — |
| `generated` | _(none)_ | `required_checks: none` on profile; not inventoried here |

Naming convention for **new** workflows: `quality`, `test`, `security`, optional
`build`, `integration`, `release-check`.

## Parameters preserved from live rulesets

Inventory and evidence retain GitHub ruleset parameters unchanged:

- `strict_required_status_checks_policy` (org repos: `false`)
- `do_not_enforce_on_create` (`false`)
- `required_status_checks`: full `{ "context": "…" }` list

Do not drop existing required job names when editing rulesets; extend by union
(see founder profile in [`README.md`](./README.md)).

## Repave exception

`opsdevcode/repave` keeps product-specific check names documented under exception
`legacy_required_check_names` in [`profiles/repos.json`](../../profiles/repos.json).
Inventory matches live ruleset; apply-script target list may differ until a staged
migration (Track 04 remediation Phase 4).

## Refresh evidence

```bash
# From repo root; GET only
gh api repos/opsdevcode/overpass/rulesets
gh api repos/opsdevcode/overpass/rulesets/<id>
```

After refresh, update `ci-required-check-evidence.json`,
`profiles/required-check-contexts.v1.json`, and re-run:

```bash
./tests/validate-governance.sh
```

## Verification

Offline validation (no `gh`):

```bash
python3 scripts/github_governance_audit.py --validate
```

Checks mapping ↔ inventory ↔ pinned evidence alignment and baseline supersets.