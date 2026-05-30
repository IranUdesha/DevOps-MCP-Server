---
id: azure-devops-pipeline
title: Azure DevOps YAML Pipeline Instructions
type: instruction
category: cicd
tags:
  - cicd
  - azure-devops
  - yaml
  - pipeline
  - instructions
version: "1.0"
---

# Azure DevOps YAML Pipeline Instructions

## Rules

1. **YAML pipelines only.** Classic (UI) pipelines are forbidden for new
   projects. Existing classic pipelines must be migrated.
2. **Pipeline YAML lives in the repository** under `.azure/` or
   `azure-pipelines/`.
3. **Variable groups for environment-specific config.** No hardcoded values in
   pipeline YAML. Link variable groups to Azure Key Vault for secrets.
4. **Service connections for external auth** (Azure, GitHub, Docker registry).
   No long-lived credentials in variables.
5. **Pool configuration:** `ubuntu-latest` for Linux builds; `windows-latest`
   only when strictly required.
6. **Approval environments** are defined in the Azure DevOps UI and referenced
   from `deployment` jobs via `environment:`.
7. **Pipeline templates** for repeated patterns — store in a central shared
   `pipeline-templates` repo and reference via `resources.repositories`.
8. **`displayName:` on every step.** Anonymous steps are rejected in PR review.

## Example pipeline structure

```yaml
trigger:
  branches:
    include:
      - main
  tags:
    include:
      - 'v*.*.*'

variables:
  - group: hbiz-shared-prod          # links to Key Vault
  - name: imageRepository
    value: hbiz-api
  - name: containerRegistry
    value: hbizprod.azurecr.io

resources:
  repositories:
    - repository: templates
      type: git
      name: platform/pipeline-templates
      ref: refs/tags/v2.0.0

stages:
  - stage: Build
    jobs:
      - job: BuildAndTest
        pool:
          vmImage: ubuntu-latest
        steps:
          - task: UsePythonVersion@0
            displayName: "Use Python 3.11"
            inputs:
              versionSpec: "3.11"

          - script: |
              pip install -r requirements.txt
              pytest tests/ -v --cov=src --cov-report=xml
            displayName: "Install deps and run tests"

          - template: build/docker-build.yml@templates
            parameters:
              imageRepository: $(imageRepository)
              containerRegistry: $(containerRegistry)
              tag: $(Build.SourceVersion)

  - stage: DeployDev
    dependsOn: Build
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: Deploy
        environment: hbiz-dev
        pool:
          vmImage: ubuntu-latest
        strategy:
          runOnce:
            deploy:
              steps:
                - template: deploy/k8s-deploy.yml@templates
                  parameters:
                    namespace: hbiz-dev
                    image: $(containerRegistry)/$(imageRepository):$(Build.SourceVersion)

  - stage: DeployProd
    dependsOn: DeployDev
    condition: and(succeeded(), startsWith(variables['Build.SourceBranch'], 'refs/tags/v'))
    jobs:
      - deployment: Deploy
        environment: hbiz-prod        # has required approvers configured in ADO
        pool:
          vmImage: ubuntu-latest
        strategy:
          runOnce:
            deploy:
              steps:
                - template: deploy/k8s-deploy.yml@templates
                  parameters:
                    namespace: hbiz-prod
                    image: $(containerRegistry)/$(imageRepository):$(Build.SourceVersion)
```
