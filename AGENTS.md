# Agent instructions (OpsDevCode org)

Canonical governance: [`GOVERNANCE.md`](GOVERNANCE.md), [`docs/governance/README.md`](docs/governance/README.md).

## Operating model

- **Founder governance profile** is the active org-wide model (single human maintainer).
- Execute authorized work to completion; do not return manual runbooks for actions you can run with existing credentials.
- Escalate only: missing permissions, material security risk, irreversible production impact, spend, or explicit founder-only authorization.

## Always preserve

- Pull requests to `main`, required CI/security checks, promotion-gate on infra, artifact provenance rules.
- No fake reviewers, no AI-as-independent-approval, no standing admin ruleset bypass.

## Separate authorization (do not assume)

- Production cluster deploy (`deploy-*` workflows, apply jobs).
- Secrets Manager credential create/rotate and shared trust material.
- Governance/ruleset changes outside documented apply scripts without founder request.

## Repos

- Classify via `profiles/repos.json`. Product repos publish; **only** `repave-aws-infra` deploys production runtime.