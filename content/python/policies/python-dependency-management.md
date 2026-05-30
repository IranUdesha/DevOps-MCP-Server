---
id: python-dependency-management
title: Python Dependency Management Policy
type: policy
category: python
tags:
  - python
  - dependencies
  - poetry
  - policy
version: "1.0"
---

# Python Dependency Management Policy

## Rules

1. **Poetry is the only dependency manager.** Never `pip install` directly into a
   dev environment. Always go through `poetry add` / `poetry add --group dev`.
2. **Re-export `requirements.txt` after every dependency change:**

   ```bash
   poetry export -f requirements.txt --output requirements.txt --without-hashes
   ```

3. **Commit both `pyproject.toml` AND `poetry.lock`.** The lock file pins exact
   transitive versions and is required for reproducible builds.
4. **`requirements.txt` is what Azure DevOps pipelines and Dockerfiles use.**
   Keep it in sync with the lock file at all times — CI must fail if they drift.
5. **Pin major versions in `pyproject.toml`:** use `^2.0`, `~1.4`, or
   `>=2.0,<3.0`. Never use unpinned (`*`) or floating constraints.
6. **No direct `pip install` in `Dockerfile`.** Use `pip install -r requirements.txt`
   only — never `pip install <pkg>` lines.
7. **Audit dependencies monthly:**

   ```bash
   pip-audit -r requirements.txt
   ```

   Fail the pipeline on any HIGH or CRITICAL CVE.
8. **Separate dev dependencies** with `[tool.poetry.group.dev.dependencies]`.
   Production images must be built from the non-dev export only:

   ```bash
   poetry export -f requirements.txt --output requirements.txt --without-hashes --only main
   ```

## CI check (recommended)

```yaml
- script: |
    poetry export -f requirements.txt --output /tmp/req.txt --without-hashes
    diff requirements.txt /tmp/req.txt
  displayName: "Verify requirements.txt is in sync with poetry.lock"
```
