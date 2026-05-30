---
id: terraform-coding-standards
title: Terraform Coding Standards
type: instruction
category: terraform
tags:
  - terraform
  - coding-standards
  - formatting
  - naming
version: "1.0"
---

# Terraform Coding Standards

## 1. Run `terraform fmt` before every commit — enforced in CI

```bash
terraform fmt -recursive -check
```

CI must fail if any file is unformatted.

## 2. Declare all variables in `variables.tf` with `type`, `description`, and validation

```hcl
variable "environment" {
  type        = string
  description = "Deployment environment. Must be one of: dev, staging, prod."

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging, or prod."
  }
}
```

## 3. Use `locals` for repeated expressions — never duplicate

```hcl
locals {
  common_tags = {
    environment  = var.environment
    project      = var.project
    owner        = var.owner
    managed-by   = "terraform"
  }
}

resource "azurerm_resource_group" "main" {
  name     = "rg-${var.project}-${var.environment}"
  location = var.location
  tags     = local.common_tags
}
```

## 4. Resource naming — `{service}-{resource_type}-{environment}`

Examples: `hbiz-vnet-prod`, `hbiz-aks-dev`, `hbiz-kv-staging`.

## 5. One resource (or logical group) per file for complex modules

```
modules/networking/
├── main_vnet.tf
├── main_subnets.tf
├── main_nsg.tf
├── variables.tf
└── outputs.tf
```

## 6. Use data sources instead of hardcoded IDs

```hcl
# DO
data "azurerm_key_vault" "shared" {
  name                = "kv-hbiz-shared"
  resource_group_name = "rg-shared-prod"
}

resource "azurerm_key_vault_secret" "api_key" {
  name         = "api-key"
  value        = var.api_key
  key_vault_id = data.azurerm_key_vault.shared.id
}

# DON'T
resource "azurerm_key_vault_secret" "api_key" {
  key_vault_id = "/subscriptions/abc.../vaults/kv-hbiz-shared"
}
```

## 7. Tag every resource

Required tags: `environment`, `project`, `owner`, `managed-by=terraform`.

## 8. Never commit `.terraform/` or `*.tfstate*`

Already in the org-wide `.gitignore`. Pre-commit hook should block accidental adds.
