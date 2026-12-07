# Dispatch and environment trust — verified issuance (no automation mint)

Bounded Pulumi declares **schema only** (`pulumi/dispatch_auth_secret.py`,
`pulumi/environment_trust_secret.py`). Secrets Manager objects are **operator-created**.

## Consumers

| Secret | Keys | Kubernetes consumer | Runtime use |
| --- | --- | --- | --- |
| `repave-prod/dispatch` | `operator-token`, `repave-api-token`, `confirm-secret` | ESO `dispatch/dispatch-auth` | `DISPATCH_OPERATOR_TOKEN`, `REPAVE_API_TOKEN`, `REPAVE_ENVIRONMENT_CONFIRM_SECRET` (optional refs) |
| `repave-prod/environment` | `confirm-secret`, optional `notify-webhook-url` | ESO `repave/repave-environment` | Repave engine `REPAVE_ENVIRONMENT_CONFIRM_SECRET` for HMAC on `POST /api/v2/environments/request` |

`confirm-secret` **must match** in both secrets (`environment_trust_secret.py`).

## Issuance (founder/operator, out of band)

1. **operator-token** — high-entropy secret (e.g. `openssl rand -hex 32`). Dispatch compares Bearer/Basic to `DISPATCH_OPERATOR_TOKEN` (`dispatch/web/intent.py`). No repo script mints production values.

2. **repave-api-token** — same class as cluster Repave `api-token` / `REPAVE_API_TOKEN` (generator/admin bearer). Documented generation: `openssl rand -hex 24` in `repave/docs/operations/auth0-portal.md`. Store in `repave-prod/dispatch` property `repave-api-token`; mount as `REPAVE_API_TOKEN` for Dispatch → Repave API calls.

3. **confirm-secret** — shared HMAC key (e.g. `openssl rand -hex 32`). Engine reads `REPAVE_ENVIRONMENT_CONFIRM_SECRET` (`environment_sandbox_confirm.py`). Write the **same** value to:
   - `repave-prod/dispatch` → `confirm-secret`
   - `repave-prod/environment` → `confirm-secret`

## Bounded AWS write (single maintenance window)

Prerequisite: AWS auth to account `539127983433`, `secretsmanager:CreateSecret` / `PutSecretValue` on the two names only.

```bash
# Prepare JSON files locally (never commit). Example shape only:
# dispatch.json: {"operator-token":"…","repave-api-token":"…","confirm-secret":"…"}
# environment.json: {"confirm-secret":"<same as dispatch>","notify-webhook-url":""}

aws secretsmanager create-secret --region us-east-1 \
  --name repave-prod/dispatch \
  --secret-string file://dispatch.json

aws secretsmanager create-secret --region us-east-1 \
  --name repave-prod/environment \
  --secret-string file://environment.json
```

If a name already exists, use `put-secret-value` instead of `create-secret` (do not overwrite live trust without coordinated rotation).

## Verification (read-only)

```bash
aws secretsmanager describe-secret --secret-id repave-prod/dispatch --region us-east-1
aws secretsmanager describe-secret --secret-id repave-prod/environment --region us-east-1
kubectl -n dispatch get externalsecret dispatch-auth
kubectl -n repave get externalsecret repave-environment
```

ESO should reach `Ready=True` without logging secret values. `/intent` stays fail-closed until `dispatch-auth` keys populate.

## Production automation boundary

Creating SM secrets does **not** merge promotion PRs or enable `deploy-dispatch` (remains `disabled_manually`). Enabling deploy workflows requires separate founder deploy authorization.