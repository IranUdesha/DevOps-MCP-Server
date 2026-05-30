---
id: cicd-pipeline-design-patterns
title: CI/CD Pipeline Design Patterns
type: skill
category: cicd
tags:
  - cicd
  - pipeline
  - design-patterns
  - azure-devops
  - skill
version: "1.0"
---

# CI/CD Pipeline Design Patterns

## Stage pattern

```
┌───────┐   ┌──────┐   ┌──────┐   ┌─────────┐   ┌──────────┐   ┌─────────────┐
│ Build │──▶│ Test │──▶│ Scan │──▶│ Package │──▶│ Deploy   │──▶│   Gate ⛔   │
└───────┘   └──────┘   └──────┘   └─────────┘   │  Dev     │   │ (approver)  │
                                                └─────┬────┘   └──────┬──────┘
                                                      │               │
                                                      ▼               ▼
                                            ┌───────────────┐   ┌──────────────┐
                                            │  Deploy       │──▶│   Gate ⛔    │
                                            │  Staging      │   │ (approver)   │
                                            └───────────────┘   └──────┬───────┘
                                                                       ▼
                                                              ┌─────────────────┐
                                                              │  Deploy Prod    │
                                                              └─────────────────┘
```

## Patterns

1. **Fail fast.** Lint and unit tests run first, before build or scan stages.
2. **Artifact promotion.** Build the artifact **once** in the Build stage and
   promote the same artifact (same digest) through every environment. Never
   rebuild per environment.
3. **Environment gates.** Manual approval required before Staging and
   Production. Use Azure DevOps Environments with required reviewers.
4. **Feature branch pipelines** run only Build + Test + Scan — no deployments.
5. **Main/trunk pipelines** run all stages including auto-deploy to Dev.
6. **Tag-based release pipelines** are triggered by a semver tag (e.g.
   `v1.4.2`) and walk all environments with gates between each.
7. **Concurrency control.** Only one deployment per environment at a time —
   queue subsequent runs.
8. **Rollback path is part of the pipeline.** Every release stage must expose a
   "rollback to previous artifact" operation as a separate job.

## Naming conventions

| Trigger | Pipeline name | Stages |
|---------|---------------|--------|
| PR / feature branch | `<repo>-pr` | Build, Test, Scan |
| `main` push | `<repo>-ci` | Build, Test, Scan, Package, Deploy Dev |
| Tag `v*` | `<repo>-release` | Package (promote) → Staging → Prod (gated) |
