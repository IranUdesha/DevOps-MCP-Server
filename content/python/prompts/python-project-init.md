---
id: python-project-init
title: Python Project Initialisation Checklist
type: prompt
category: python
tags:
  - python
  - prompt
  - project-init
  - scaffold
  - poetry
version: "1.0"
---

# Python Project Initialisation Checklist

Use this prompt verbatim when bootstrapping a new Python project at hBiz.

> Generate a new Python 3.11+ project named `<project-name>` following the hBiz
> clean architecture standards. Complete every step below in order. Do not skip
> any step. Do not use placeholders.

## Step 1 — Create project folder and initialise Poetry

```bash
mkdir <project-name> && cd <project-name>
poetry init --no-interaction --name <project-name> --python "^3.11"
poetry add pydantic pydantic-settings
poetry add --group dev pytest pytest-cov ruff mypy
```

## Step 2 — Folder structure

```
<project-name>/
├── main.py
├── src/
│   ├── core/
│   ├── services/
│   ├── models/
│   └── utils/
├── config/
└── tests/
```

```bash
mkdir -p src/core src/services src/models src/utils config tests
New-Item src/__init__.py, src/core/__init__.py, src/services/__init__.py, `
         src/models/__init__.py, src/utils/__init__.py, config/__init__.py, `
         tests/__init__.py -ItemType File
```

## Step 3 — `config/settings.py` with Pydantic BaseSettings

Single source of truth for all config. Every value comes from an env var.

## Step 4 — `src/utils/logger.py`

`get_logger(__name__)` factory configured from `LOG_LEVEL` / `LOG_FORMAT`.

## Step 5 — `src/core/exceptions.py`

Base class `<Project>Error(Exception)` plus one specific subclass per failure mode.

## Step 6 — `main.py` entry point

Wires settings → logger → app. Returns `int`. `sys.exit(main())` at module bottom.

## Step 7 — `.env.example`

Document every env var with a comment. No real values. Mark required vars `REQUIRED`.

## Step 8 — `.gitignore`

Include: `.env`, `__pycache__/`, `*.pyc`, `.venv/`, `venv/`, `dist/`, `build/`,
`*.egg-info/`, `.pytest_cache/`, `.coverage`, `htmlcov/`, `.mypy_cache/`,
`.ruff_cache/`.

## Step 9 — `README.md`

Sections: Overview, Architecture, Prerequisites, Local Setup, Environment Variables,
Testing, Project Structure.

## Step 10 — Export `requirements.txt`

```bash
poetry export -f requirements.txt --output requirements.txt --without-hashes
```

Commit both `pyproject.toml`, `poetry.lock`, and `requirements.txt`.
