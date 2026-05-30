---
id: general-secrets-management
title: Secrets Management Policy
type: policy
category: general
tags:
  - general
  - secrets
  - security
  - policy
  - keyvault
  - azure
version: "1.0"
---

# Secrets Management Policy

## Rules

1. **No secrets in source control. Ever.**
   - No API keys, passwords, certificates, connection strings, tokens.
   - `.env` files are local-only and MUST be listed in `.gitignore`.
   - Commit only `.env.example` with placeholder values.
2. **All secrets live in Azure Key Vault** (or AWS Secrets Manager / GCP
   Secret Manager for those clouds). Direct OS env vars are acceptable only
   for local development.
3. **Access via managed identity / workload identity.** Service principals
   with client secrets are deprecated and forbidden for new workloads.
4. **Pipelines retrieve secrets from Key Vault via variable groups** linked
   to the vault. Pipeline variables marked `secret` for all credential values.
5. **Secret rotation policy:**
   - API keys: rotate every 90 days
   - Service principal credentials: rotate every 180 days
   - Database passwords: rotate every 90 days
   - Certificates: rotate before expiry (alert at 30 days remaining)
6. **Audit logs are mandatory.** Key Vault diagnostic logs must be enabled
   and shipped to the central SIEM. All `Get` and `Set` events retained
   ≥ 365 days.
7. **Pre-commit secret scanning.** Every developer runs `gitleaks` or
   `detect-secrets` as a pre-commit hook. CI re-runs the scan on every PR.
8. **Compromise response.**
   - If a secret is committed (even briefly), it is considered compromised.
   - Rotate immediately. Purging git history alone is NOT sufficient.
   - File an incident ticket within 1 hour.
9. **Naming convention** in Key Vault: `<env>-<app>-<purpose>`, e.g.
   `prod-hbiz-api-db-password`.
10. **No secrets in logs.** Loggers must scrub `Authorization`, `X-API-Key`,
    `password`, `token`, and similar fields. Reviewers must check every PR
    that adds logging.

## Recommended toolchain

- **Storage:** Azure Key Vault with RBAC (not access policies)
- **Runtime injection:** Azure Workload Identity (AKS) or Managed Identity (VM/App Service)
- **CI:** Azure DevOps Variable Groups linked to Key Vault
- **Local dev:** `.env` from `.env.example`, never shared
- **Scanning:** `gitleaks` in pre-commit + CI; GitHub Advanced Security secret scanning enabled on the repo
