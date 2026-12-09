# Repave family ruleset remediation plan (Track 04)

Read-only inventory captured **2026-12-09** via `gh api` (no ruleset mutations in
this track). Machine-readable snapshot:
[`repave-family-ruleset-evidence.json`](./repave-family-ruleset-evidence.json).

Repositories in scope:

| Repository | Default branch ruleset ID | Rules UI |
| --- | ---: | --- |
| `opsdevcode/repave` | 19653825 | https://github.com/opsdevcode/repave/rules/19653825 |
| `opsdevcode/repave-operator` | 21836653 | https://github.com/opsdevcode/repave-operator/rules/21836653 |
| `opsdevcode/repave-cli` | 21836668 | https://github.com/opsdevcode/repave-cli/rules/21836668 |
| `opsdevcode/repave-corpus` | 21836669 | https://github.com/opsdevcode/repave-corpus/rules/21836669 |

Org-level rulesets applying to these repos: **none** (`GET orgs/opsdevcode/rulesets`
returned `[]`).

## Executive summary

All four repos enforce an active **`main branch`** repository ruleset with pull
request gating, a large (Repave) or minimal (satellites) required-check list, and
`non_fast_forward` (no force-push). **Gaps vs founder policy** (`docs/governance/README.md`,
`GOVERNANCE.md`):

1. **Default branch deletion is not blocked** — the `deletion` rule is absent on
   every repo (reference: `mint-registry` includes `deletion` with zero bypass).
2. **Standing admin ruleset bypass** — `bypass_actors` is
   `RepositoryRole` / `actor_id` **5** / `bypass_mode` **`always`** (repository
   Administrator). This bypasses PR and check requirements for any token or user
   with admin on the repo.
3. **Release automation depends on that bypass** — `REPAVE_RELEASE_TOKEN` and
   versioned ruleset JSON in `repave` document Administrator bypass so
   semantic-release can push to `main` and merge release PRs without CI.
4. **Repave-only founder drift** — live ruleset still has
   `require_extra_approval_for_unattributed_changes: true` (founder profile removed
   this). Umbrella merge ergonomics are squash-only at the repo level, but the
   ruleset still allows merge/squash/rebase in `allowed_merge_methods`.
5. **Satellite merge ergonomics drift** — `repave-operator`, `repave-cli`, and
   `repave-corpus` still allow merge commit and rebase at the repository level
   (unlike `repave` and first-class baseline in `scripts/apply-github-governance.py`).

Remediation goal: **block default-branch deletion**, **remove unconditional admin
bypass**, and **narrow any remaining exception** to auditable, PR-only release paths
— without re-introducing standing Administrator `always` bypass.

## Automation identities (release and ruleset sync)

| Identity | Where used | Permissions / role | Ruleset interaction |
| --- | --- | --- | --- |
| `github-actions[bot]` | Git author in `release.yml` across the family | Workflow `GITHUB_TOKEN` scoped per workflow (`contents: write`, `pull-requests: write`; operator/corpus also `packages: write`) | Does **not** bypass rulesets by itself |
| **`REPAVE_RELEASE_TOKEN`** (org/repo secret) | `release.yml` checkout/`gh`/`git push`; `sync-ruleset.yml` on `repave` | PAT (or equivalent) tied to an account with **repository Administrator**; documented in `repave` CONTRIBUTING / `.github/rulesets/README.md` | Relies on **Administrator `always` bypass** to push version commits, merge `chore/release/*`, and `PUT` rulesets |
| Default `GITHUB_TOKEN` | CI workflows, non-release automation | Usually read-only or check-scoped per workflow | Normal PR path only |
| Human founder (org admin) | Merge after green CI, governance changes | Org/repo admin | Can use the same Administrator bypass today |

**GitHub Actions Integration bypass** (`actor_id` 15368) was attempted on infra and
rejected by GitHub (422 — actor must belong to ruleset source). Recorded as
`actions_ruleset_bypass_unsupported` in `profiles/repos.json` for `repave` and
`repave-aws-infra`. **No justified standing bypass** exists on mint-registry /
specmint repos (zero `bypass_actors`).

### Release workflows (active)

| Repository | Workflow | Path | Workflow ID |
| --- | --- | --- | ---: |
| `repave` | Release | `.github/workflows/release.yml` | 318522137 |
| `repave` | Release contract | `.github/workflows/release-check.yml` | 379165912 |
| `repave-operator` | Release | `.github/workflows/release.yml` | 345669932 |
| `repave-operator` | Release contract | `.github/workflows/release-check.yml` | 379165928 |
| `repave-cli` | Release | `.github/workflows/release.yml` | 345670059 |
| `repave-cli` | Release contract | `.github/workflows/release-check.yml` | 379165959 |
| `repave-corpus` | Release | `.github/workflows/release.yml` | 345669782 |
| `repave-corpus` | Release contract | `.github/workflows/release-check.yml` | 379165967 |

Triggers: `push` to `main` (with docs/markdown `paths-ignore`) and `workflow_dispatch`.
Satellite `release.yml` flows already open **`chore/release-${VERSION}`** PRs for many
bumps; umbrella `repave` release is heavier (pre-tag test matrix) and still assumes
admin bypass for direct promotion where implemented.

`sync-ruleset.yml` exists on **`repave` only** — on push to `main` when
`.github/rulesets/**` changes, it `PUT`s `main-branch.json` using
`REPAVE_RELEASE_TOKEN` (serialized via concurrency group `sync-ruleset`).

## Required status checks (live ruleset)

### `opsdevcode/repave` (20 contexts)

`engine-unit`, `engine-portal`, `engine-slow`, `specmint-cross-process`,
`Python quality and security`, `commitlint`, `semantic-pull-request`,
`operator-test`, `operator-e2e`, `chart-validate`, `chart-smoke`,
`chart-smoke-decomposed`, `chart-smoke-multi-replica`, `chart-smoke-backstage`,
`CodeQL (python)`, `CodeQL (javascript-typescript)`, `CodeQL (go)`,
`dependency review`, `backstage-audit`, `a11y`.

Source: `GET /repos/opsdevcode/repave/rulesets/19653825`. Domain-specific names are
**intentional** (`profiles/product.json` notes Repave may keep product check names).

### Satellites

| Repository | Required contexts |
| --- | --- |
| `repave-operator` | `operator-test`, `commitlint`, `semantic-pull-request` |
| `repave-cli` | `cli-test`, `commitlint`, `semantic-pull-request` |
| `repave-corpus` | `corpus-layout`, `commitlint`, `semantic-pull-request` |

`release-check` is **not** listed as a required ruleset context on any of the four
repos at inventory time (contrast `mint-registry`, which requires `release-check`).

## Bypass usage (evidence)

All four repos share the same bypass shape:

```json
{
  "actor_id": 5,
  "actor_type": "RepositoryRole",
  "bypass_mode": "always"
}
```

In GitHub repository rulesets, `actor_id` **5** with `RepositoryRole` is the
**Administrator** repository role. `bypass_mode: always` skips **all** rules in the
ruleset (not only pull request).

Reproduce:

```bash
gh api repos/opsdevcode/repave/rulesets/19653825 --jq '.bypass_actors'
gh api repos/opsdevcode/repave-operator/rulesets/21836653 --jq '.bypass_actors'
gh api repos/opsdevcode/repave-cli/rulesets/21836668 --jq '.bypass_actors'
gh api repos/opsdevcode/repave-corpus/rulesets/21836669 --jq '.bypass_actors'
```

Compare compliant baseline:

```bash
gh api repos/opsdevcode/mint-registry/rulesets --jq '.[0].id' \
  | xargs -I{} gh api repos/opsdevcode/mint-registry/rulesets/{} \
  --jq '{bypass_actors, rule_types: [.rules[].type]}'
```

## Gap matrix

| Control | Target (founder / `apply-github-governance.py`) | Repave | Operator | CLI | Corpus |
| --- | --- | --- | --- | --- | --- |
| `pull_request` on `main` | yes | yes | yes | yes | yes |
| `non_fast_forward` | yes | yes | yes | yes | yes |
| **`deletion` (block delete `main`)** | yes | **no** | **no** | **no** | **no** |
| `bypass_actors` | **empty** | **admin always** | **admin always** | **admin always** | **admin always** |
| `require_extra_approval_for_unattributed_changes` | false | **true** | false | false | false |
| `allowed_merge_methods` | `squash` only | merge/squash/rebase | merge/squash/rebase | merge/squash/rebase | merge/squash/rebase |
| Repo merge: squash only | yes | yes | **no** | **no** | **no** |
| Required checks | per repo | 20 product checks | 3 | 3 | 3 |

## Remediation plan (no live mutation in Track 04)

Work is ordered so release trains keep working while bypass is narrowed.

### Phase 0 — This document + evidence (complete in Track 04)

- Pin API snapshot under `docs/governance/repave-family-ruleset-evidence.json`.
- Align program tracking with `GOVERNANCE.md` § “Eight pre-existing rulesets”.

### Phase 1 — Block default branch deletion (low risk)

For each ruleset ID above, **add** rule `{"type": "deletion"}` with existing PR and
check rules unchanged.

Execution (founder or `apply-github-governance.py` extension after backup):

```bash
# Example pattern — backup first per docs/governance/README.md rollback section
gh api repos/opsdevcode/repave/rulesets/19653825 > /tmp/repave-19653825.before.json
# PUT merged payload: existing rules + deletion; do not expand bypass_actors
```

**Acceptance:** `gh api ... --jq '[.rules[].type]'` includes `deletion` on all four;
`bypass_actors` unchanged until Phase 3.

### Phase 2 — Release path without admin bypass (prerequisite for Phase 3)

1. **Confirm PR-only semver** on all satellites (no direct `git push` to `main` from
   `release.yml`; merge release PR with default `GITHUB_TOKEN` + founder merge).
2. **Umbrella `repave`:** align `release.yml` with the same PR-only model (version
   branch + PR + squash merge). Remove documentation that requires Administrator
   bypass in `.github/rulesets/README.md` and CONTRIBUTING.
3. **`sync-ruleset.yml`:** run ruleset `PUT` via **founder-initiated** workflow or
   fold ruleset updates into `opsdevcode/.github` governance apply after Phase 3
   (no standing admin token bypass).
4. **Token hardening:** scope `REPAVE_RELEASE_TOKEN` to minimum needed; prefer
   org-installed GitHub App with contents/PR permissions **without** admin bypass
   (known limitation: App cannot be ruleset bypass actor today).

**Acceptance:** A simulated release completes with **empty** `bypass_actors` on a
test repo or dry-run branch protection report.

### Phase 3 — Remove standing Administrator bypass

For each repo:

```json
"bypass_actors": []
```

Optional **narrow** exception (only if Phase 2 cannot close a gap):

- Prefer **no bypass**.
- Do **not** re-add `RepositoryRole` Administrator / `always`.
- If GitHub ships org-owned App bypass for repository rulesets, use
  `bypass_mode: pull_request` only for a named integration actor — document actor ID
  and justification in `docs/governance-mutations.md`.

**Acceptance:** `bypass_actors` empty; release and sync still green; founder manual
merge remains the human gate.

### Phase 4 — Structural alignment

| Item | Action |
| --- | --- |
| Repave `require_extra_approval_for_unattributed_changes` | set `false` (founder profile) |
| `allowed_merge_methods` | `["squash"]` on all four |
| Satellite repo merge settings | `PATCH` to squash-only, delete branch on merge (match `apply-github-governance.py`) |
| `repave/.github/rulesets/main-branch.json` | remove Administrator from `bypass_actors`; add `deletion`; squash-only |
| `scripts/apply-github-governance.py` | add `repave-operator`, `repave-cli`, `repave-corpus` with satellite check names |
| `profiles/repos.json` | assign satellites to `product` (or `generated` if policy changes) and drop bypass exception when remediated |
| `release-check` | decide per repo whether to add as required context after workflow is stable |

### Phase 5 — Verification

```bash
./scripts/audit-github-governance.sh
python3 scripts/github_governance_audit.py --repos repave,repave-operator,repave-cli,repave-corpus
gh ruleset check main --repo opsdevcode/repave
```

Expect: `deletion` present, `bypass_actors` empty, DRIFT cleared for bypass/deletion
in audit output.

## Commands used for this inventory

```bash
gh api repos/opsdevcode/{repave,repave-operator,repave-cli,repave-corpus}/rulesets
gh api repos/opsdevcode/{repo}/rulesets/{id}
gh api repos/opsdevcode/{repo}/actions/workflows --paginate
gh api repos/opsdevcode/{repo} --jq '{allow_squash_merge,allow_merge_commit,allow_rebase_merge,delete_branch_on_merge,allow_auto_merge}'
gh api orgs/opsdevcode/rulesets
```

## References

- Founder profile: [`README.md`](./README.md)
- Mutation log / bypass debt: [`../governance-mutations.md`](../governance-mutations.md)
- Apply script target shape: [`../../scripts/apply-github-governance.py`](../../scripts/apply-github-governance.py) (`ruleset_payload`, `deletion`, empty bypass)
- Prior audit row: [`../../GOVERNANCE.md`](../../GOVERNANCE.md) (Repave family deletion + admin bypass)