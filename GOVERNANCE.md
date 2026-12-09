# Repository governance

Engineering source of truth for how OpsDevCode GitHub repositories are
classified and what controls they are **supposed** to have.

This repository (`opsdevcode/.github`) owns the model. Product repos do not.
`scripts/audit-github-governance.sh` is **read-only**.
`scripts/apply-github-governance.py --apply` mutates first-class GitHub settings
and must not be run against generated repos.

Company operating conventions (CI names, release invariants, secrets, backup,
production-readiness, new-repo baseline, generated-repo split):
[`docs/engineering-foundations.md`](docs/engineering-foundations.md).

The **public product portfolio** (company vs four products vs Convergence) is
[`portfolio/README.md`](portfolio/README.md). GitHub `product` profiles include
Relay as an internal runtime repo; Relay is not a marketed OpsDevCode product.

## Purpose

Answer, for any repo:

1. Which profile applies?
2. Which controls are required?
3. Which controls are not migrated yet (`NOT_YET_ENFORCED`)?
4. Which controls drifted after adoption (`DRIFT`)?
5. Which exceptions are recorded?

## Repository profiles

| Profile | File | Applies to |
| --- | --- | --- |
| product | `profiles/product.json` | Repave, Overpass, Toll, Dispatch, Relay |
| infra | `profiles/infra.json` | `repave-aws-infra` |
| web | `profiles/web.json` | `opdevcode-website` |
| docs | `profiles/docs.json` | Convergence |
| org-meta | `profiles/org-meta.json` | this repo |
| generated | `profiles/generated.json` | Repave-emitted bootstrap/demo modules |

Mapping: `profiles/repos.json`. Unmapped org repos are **UNCLASSIFIED** (never
silently treated as product or generated).

Generated repos are **not** audited by default. Optional:
`./scripts/audit-github-governance.sh --include-generated`.

Do not classify side OSS (`kubesnooze`, `cursor-rules`, …) as generated.

## Universal structural baseline (2026-12-08)

Founder decision `D-2026-12-08-universal-baseline`: every repository in the
authenticated organization is subject to the common structural baseline.
Classification adds controls. It does not exempt a repository. This includes
generated, bootstrap, community, research, experimental, and side repositories.
Archived repositories are assessed by lifecycle. `cloudopt` is archived and
already has an active ruleset.

The structural baseline is pull request required on the default branch,
force-push denied, deletion denied, and no ruleset bypass actor. Product
required-check names are not copied onto unrelated repositories. The historical
sentences that say not to copy first-class rulesets onto generated repositories
still apply to product-specific checks and profiles. They do not exempt a
repository from the structural baseline.

Live containment rulesets named `opsdevcode-default-branch` were created
through the GitHub API because `apply-github-governance.py` only mutates the
nine mapped first-class repositories and refuses to create a missing ruleset
except for the website. Those API creates are temporary. The replacement is a
Repave observe/plan capability fed by a Mint requirements artifact and
Overpass observations. This repository remains the human-readable record until
that path is verified. No required status checks were added by the containment
rulesets.

Repositories that already had classic branch protection kept it. A ruleset
with zero bypass actors was added beside that protection. Talentlayer's
classic rule still requires one approval.

Org-level rulesets were read on 2026-12-08. The organization plan is
enterprise. The ruleset list is empty. Two-factor enforcement is off. No
organization ruleset was created. Repository containment rulesets stay until
an organization ruleset is applied and inheritance is verified.

Desired organization ruleset shape, compatibility assessment, and read-only
verification steps:
[`docs/governance/org-ruleset-desired-state.v1.json`](docs/governance/org-ruleset-desired-state.v1.json).
This repository documents and audits; it does not apply org rulesets without a
separate authorized apply path.

## Eight pre-existing rulesets, read 2026-12-08

| Repository | Structural result |
| --- | --- |
| mint-registry | Active default-branch ruleset, zero bypass, pull request, force-push denied, deletion denied, plus required checks validate, semantic-pull-request, commitlint, and release-check. Tag ruleset blocks tag deletion and update. |
| specmint-language, specmint, specmint-platform | Same structural rules, zero bypass, required checks semantic-pull-request and commitlint. |
| repave-operator, repave-corpus, repave-cli | Pull request and force-push denied, required checks present, deletion rule absent, repository admin bypass always. Checks were not removed. |
| cloudopt | Archived. Pull request with one approval, deletion denied, force-push denied. Organization admin and one user bypass always. Left unchanged because it is archived. |

Domain-specific CI stays in the product repo (Repave chart smoke, operator
tests, Backstage audit, language CodeQL, integration suites). Governance
standardizes the baseline only.

## Visibility policy

| Visibility | Repositories |
| --- | --- |
| private | Repave, Overpass, Toll, Dispatch, Relay, `repave-aws-infra` |
| public | `opdevcode-website`, Convergence, `.github` |
| private by default | generated (profile `generated`) |

Intent:

- Public source is **not** required for product GTM.
- Commercial runtime/source stays private (Relay included: internal service).
- Convergence stays public as a body of knowledge.
- Company website may stay public.
- `.github` stays public (org profile / community files).
- Existing public generated examples may need a later review; they are not
  automatically commercial products.

Matching this table is **policy**, not drift.

## Branch / ruleset policy

Target on the default branch (`main`):

- pull request required
- force push denied
- branch deletion denied
- conversation resolution required
- required CI checks
- no unconditional admin bypass

This file describes the **target** and the **enforced solo** path. Live
rulesets on first-class repos were aligned 2026-09-07
([`docs/governance-mutations.md`](docs/governance-mutations.md)).

## Founder governance profile (active operating model)

Adopted **2026-12-07** as the permanent OpsDevCode operating model while the
organization has a single human maintainer (founder). Not a temporary recovery
exception.

| Control | Founder profile |
| --- | --- |
| Changes to `main` | Pull request required |
| Human approving reviews | **0** (no impossible second reviewer) |
| `require_extra_approval_for_unattributed_changes` | **false** |
| `required_review_thread_resolution` | **false** when solo (avoid deadlocks without reviewers) |
| CODEOWNERS approval | **not required** (CODEOWNERS may document ownership) |
| Required CI / security checks | **unchanged** — still mandatory |
| Admin / bypass | **no** standing admin bypass on rulesets |
| Production deploy | **separate** founder authorization (not implied by merge) |
| Credential rotation / SM writes | **separate** founder authorization |

Automation and assisted engineering may implement routine work within this
policy; **automation is not independent human approval**.

Full narrative and rollback: [`docs/governance/README.md`](docs/governance/README.md).
Team / Enterprise transition profiles are documented there (inactive).

## Review / approval policy

| Profile | Target when multi-maintainer (inactive) |
| --- | --- |
| infra | 1 approval |
| product | 1 approval |
| web | 1 approval and/or CODEOWNERS when staffed |
| docs / org-meta | PR required; 0 approvals acceptable |

**Enforced today:** approvals **0** on first-class repos (`solo_zero_approvals` /
Founder profile). Re-raise counts only when the Team profile is activated.

## Bypass policy

Avoid `RepositoryRole` admin bypass = `always`.

Preferred: no bypass. If required: explicit actor, pull-request bypass only,
narrow emergency scope.

No `RepositoryRole` admin bypass = `always` on first-class repos.

GitHub Actions cannot be registered as a ruleset Integration bypass in this
org (API 422). Automation that must change `main` (Release changelog, infra
image pins) must open a PR or use an org-installed GitHub App.

## Required checks and CI naming

New workflows use:

- `quality`, `test`, `security`
- optional: `build`, `integration`, `release-check`

**Do not rename existing Repave required checks** until a dedicated
workflow+ruleset migration (dual-name / staged). Legacy protected names stay
authoritative until that slice.

`required_checks: any` means “at least one required status check”, not a
fixed job list. Product-specific jobs remain local.

Every first-class repo that runs Conventional Commits CI must require
**`semantic-pull-request`** and **`commitlint`** on `main` (union with
existing required jobs; do not drop them).

## Security baseline

Required (when the GitHub plan exposes the control):

- secret scanning
- push protection
- Dependabot alerts
- default workflow `permissions: contents: read`

Recommended for product repos: dependency-review.

CodeQL: only where Advanced Security / repo capability supports it. Do not
require it where it cannot run.

Org “GitHub recommended” configuration may exist **unenforced**. Org **2FA**
may be off. Those are **ORG SECURITY GAP** items, not repository `DRIFT`.
Do not enable them from this repo.

## Release / CD ownership

Every product owns an independent release lifecycle, even on shared infra.

Product repo owns: source, tests, artifact/container build, publish, immutable
release identity, deployment **trigger**.

Infra repo owns: cluster, namespace, runtime manifests, ingress, secret
plumbing, infrastructure resources.

A Repave release deploys Repave only. An Overpass release deploys Overpass
only. Future Toll/Dispatch the same. No family-wide deploy train.

Transitional (not fixed here): Toll/Dispatch publish without a complete
deploy owner; Relay is not yet the hosted runtime.

## Immutable release policy

GitHub Releases are the canonical release record. Downstream registries
(PyPI, GHCR, Marketplace, Open VSX, Pages) are mirrors or deferred.
Policy: [`docs/github-releases.md`](docs/github-releases.md).
Schema: `opsdevcode.release/v0`. Classification: `profiles/releases.json`.

Production uses immutable identity: git tag, full SHA, and/or digest.

- Do not create tags by hand and do not retag
- Do not synthesize provenance or GitHub Releases for unproven tags
- Do not mark a prerelease as GitHub `latest`
- `:latest` must not be the production pin and must not be published for
  prerelease/alpha images
- Do not change GHCR visibility from this repository
- Mint integration PyPI stays deferred; Mint language PyPI is a mirror

## Drift detection and adoption state

The checker is advisory until a control is **adopted**. First-class mapped
repos are `enforcement_state: adopted` for the evaluated baseline (ruleset
or branch protection, required checks, secret scanning, push protection,
Dependabot alerts). Disabling those is `DRIFT` (audit exit 1).

| Status | Meaning |
| --- | --- |
| `COMPLIANT` | Evaluable controls match the profile |
| `PARTIAL` | Matches where known; some controls `UNKNOWN` |
| `NOT_YET_ENFORCED` | Profile assigned; migration not started (`enforcement_state: pending`) |
| `DRIFT` | `enforcement_state: adopted` and live state diverged |
| `EXCEPTION` | Documented temporary deviation |
| `UNCLASSIFIED` | No mapping |
| `ERROR` | Audit/API failure |

`UNKNOWN` is **not** compliant. It is reported per control. During `pending`
it does not fail the run.

Optional `adopted_controls` on a mapping row marks individual controls as
adopted while the repo stays `enforcement_state: pending`. A mismatch on an
adopted control is `DRIFT`. Remaining profile controls stay
`NOT_YET_ENFORCED`. Do not set whole-repo `adopted` until secret scanning,
push protection, and Dependabot match the profile.

## Exceptions (documented, not accidental)

Recorded on `profiles/repos.json`.

- All first-class repos: temporary solo `0` approvals (`solo_zero_approvals`)
- Repave: legacy required-check names (`legacy_required_check_names`)
- Website: CODEOWNERS file still *requests* reviews; required code-owner
  review is **off** so solo merge is not deadlocked
- Infra: ARC cluster-admin on deploy runners (`arc_cluster_admin_debt`)
- Repave Release + infra `DEPLOY_BUMP_TOKEN`: cannot use GitHub Actions as a
  ruleset bypass actor (`actions_ruleset_bypass_unsupported`)

## Reusable workflows

- Conventional Commits: `.github/workflows/conventional-commits.yml`
- Release contract: `.github/workflows/validate-release-contract.yml`
  (`opsdevcode.release/v0`)

## Migration strategy

1. Foundation (profiles + read-only audit) — done
2. First-class PR/ruleset/merge baseline — done 2026-09-07
3. Dedicated GitHub App for Release/infra pin commits — **next**
4. Optional Repave check-name transition — later
5. Generated-repo governance — deferred
6. Org 2FA — **ORG SECURITY GAP**
7. Raise product/infra approvals to 1 when a second maintainer exists

Do not re-introduce admin `always` bypass to paper over automation.

## Audit

```bash
./scripts/audit-github-governance.sh
./scripts/audit-github-governance.sh --offline
./scripts/audit-github-governance.sh --json
```

Exit codes:

- `0` — no `DRIFT` and no `ERROR` (`NOT_YET_ENFORCED` / `EXCEPTION` / `PARTIAL` do not fail)
- `1` — one or more adopted-policy `DRIFT`
- `2` — tool/API/`ERROR` failure

GET-only `gh api`. No settings mutation.
