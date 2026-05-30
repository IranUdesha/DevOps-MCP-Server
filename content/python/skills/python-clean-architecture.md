---
id: python-clean-architecture
title: Python Clean Architecture Layers
type: skill
category: python
tags:
  - python
  - architecture
  - oop
  - clean-code
  - structure
version: "1.0"
---

# Python Clean Architecture Layers

The standard layer pattern used for every Python project at hBiz. Each layer has a
single responsibility and depends only on layers below it.

## Layer hierarchy

```
            ┌────────────────────────────────────┐
            │  main.py  (entry point — wiring)   │
            └──────────────────┬─────────────────┘
                               │
            ┌──────────────────▼─────────────────┐
            │  mcp_server/ or api/ (transport)   │
            └──────────────────┬─────────────────┘
                               │
            ┌──────────────────▼─────────────────┐
            │  src/services/ (orchestration)     │
            └──────────────────┬─────────────────┘
                               │
            ┌──────────────────▼─────────────────┐
            │  src/core/ (business logic)        │
            └──────────────────┬─────────────────┘
                               │
        ┌──────────────────────┼───────────────────────┐
        ▼                      ▼                       ▼
┌───────────────┐      ┌───────────────┐      ┌────────────────┐
│ src/models/   │      │ src/utils/    │      │ config/        │
│ (Pydantic v2) │      │ (logger, KV)  │      │ settings.py    │
└───────────────┘      └───────────────┘      └────────────────┘
```

Dependencies flow downward only. A lower layer **never** imports from an upper layer.

## Responsibilities

| Layer | Path | What goes in it |
|-------|------|-----------------|
| Entry point | `main.py` | Wires config → logger → ASGI/CLI app → run. Returns exit code. |
| Transport / API | `mcp_server/`, `api/` | HTTP/MCP/CLI surface. No business logic. |
| Services | `src/services/` | Integrations with external systems (Azure, GitHub, REST APIs). Orchestrates core. |
| Core | `src/core/` | All business logic and use cases. Pure Python, no I/O frameworks. |
| Models | `src/models/` | Pydantic v2 data models. No behaviour. |
| Utils | `src/utils/` | Shared infrastructure (logger, Key Vault client, retry helpers). |
| Config | `config/settings.py` | Single source of truth for configuration via Pydantic BaseSettings. |

## DO / DON'T

| Do | Don't |
|----|-------|
| Put validation in `src/models/` using Pydantic | Validate inline inside handlers |
| Keep `main.py` to wiring only | Embed business logic in `main.py` |
| Inject dependencies via constructors | Use module-level globals for state |
| Raise domain exceptions from `src/core/exceptions.py` | Raise raw `Exception` from `src/` |
| Read config from `Settings` once and pass it down | Call `os.getenv()` in business logic |
| Log via `get_logger(__name__)` | Use `print()` |
| Test `src/core/` without spinning up a server | Couple core to FastAPI/Starlette |
