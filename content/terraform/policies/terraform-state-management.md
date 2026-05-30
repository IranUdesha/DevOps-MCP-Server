---
id: terraform-state-management
title: Terraform State Management Policy
type: policy
category: terraform
tags:
  - terraform
  - state
  - policy
  - remote-backend
  - azure
version: "1.0"
---

# Terraform State Management Policy

## Rules

1. **Remote state storage is mandatory.** Azure Storage (Blob) for Azure projects,
   S3 for AWS. Local state files are forbidden outside of throwaway experiments.
2. **Never commit `*.tfstate` or `*.tfstate.backup` to git.** They contain
   secrets in plain text. Pre-commit hooks must block them.
3. **Enable state locking.** Azure Storage uses lease-based locking automatically.
   For S3 use a DynamoDB lock table.
4. **One state file per environment.** Never share state across `dev`/`staging`/`prod`.
   Use Terraform workspaces or separate backend keys.
5. **Use partial backend configuration** and pass sensitive values via
   `-backend-config` at `terraform init` time — never hardcoded in `.tf` files.
6. **Enable versioning on the storage account / bucket** holding state, with
   soft-delete retention of at least 30 days.
7. **Access to state storage uses Managed Identity** (Azure) or an OIDC-federated
   service principal (GitHub/Azure DevOps). Storage account keys in pipelines
   are forbidden.

## Example Azure backend block

```hcl
terraform {
  backend "azurerm" {
    # Values below are passed via -backend-config at init time.
    # resource_group_name  = "rg-tfstate-prod"
    # storage_account_name = "sthbiztfstateprod"
    # container_name       = "tfstate"
    # key                  = "networking.prod.tfstate"
  }
}
```

## CI/CD backend init

```bash
terraform init \
  -backend-config="resource_group_name=$TF_BACKEND_RG" \
  -backend-config="storage_account_name=$TF_BACKEND_SA" \
  -backend-config="container_name=$TF_BACKEND_CONTAINER" \
  -backend-config="key=networking.${ENV}.tfstate" \
  -reconfigure
```

## Storage account hardening

- TLS 1.2+ only
- `allow_blob_public_access = false`
- Network rules: deny by default, allow only the build agent subnet / private endpoint
- Diagnostic settings to Log Analytics
- Lifecycle policy archiving old state versions after 90 days
