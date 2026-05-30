---
id: terraform-module-structure
title: Terraform Module Structure
type: skill
category: terraform
tags:
  - terraform
  - modules
  - structure
  - skill
version: "1.0"
---

# Terraform Module Structure

## Required files in every module

| File | Purpose |
|------|---------|
| `main.tf` | Primary resource definitions. |
| `variables.tf` | All input variables with `type`, `description`, and `default` (only if optional). |
| `outputs.tf` | All output values with `description`. |
| `versions.tf` | `required_version` and `required_providers` with explicit version constraints. |
| `README.md` | Module purpose, inputs/outputs tables (generated with `terraform-docs`). |

## When to create a module vs use resources inline

Create a module when:

- The same set of resources is deployed three or more times.
- A logical group of resources represents a single product capability
  (e.g. "a hardened AKS cluster", "a private storage account with diagnostic settings").
- You need to expose a stable interface that hides implementation churn.

Use inline resources when:

- The configuration is a one-off and used in exactly one place.
- The resource has no meaningful variation between deployments.

## Resource naming convention

```
{provider}_{resource_type}.{purpose}_{env}
```

Examples:

```hcl
resource "azurerm_virtual_network" "core_prod"      { ... }
resource "azurerm_storage_account"  "tfstate_prod"  { ... }
resource "aws_s3_bucket"            "artifacts_dev" { ... }
```

## Example `versions.tf`

```hcl
terraform {
  required_version = ">= 1.6.0, < 2.0.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }
}
```

## Example structure of a reusable module

```
modules/aks-cluster/
├── main.tf
├── variables.tf
├── outputs.tf
├── versions.tf
├── README.md
└── examples/
    └── basic/
        ├── main.tf
        └── README.md
```
