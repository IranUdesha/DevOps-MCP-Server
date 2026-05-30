# AI Instructions — DevOps MCP Server

## Project Purpose

This repository implements an **MCP (Model Context Protocol) server** that
serves internal DevOps knowledge base (skills, instructions,
prompts, policies) to AI assistants over Streamable HTTP. The server is
intentionally **read-only**: it loads versioned Markdown content from the
`content/` tree at startup and exposes 4 MCP tools that AI clients can
call to retrieve, filter, and list that content.

When working in this repo, treat it as a production service — not a demo.
Every change must be runnable, tested, and consistent with the conventions
below.

## Architecture

| Layer              | Module                            | Responsibility                                        |
|--------------------|-----------------------------------|-------------------------------------------------------|
| Entry              | `main.py`                         | Boots uvicorn with the Starlette app                  |
| ASGI / transport   | `mcp_server/app.py`               | Starlette app, `/health`, mounts FastMCP at `/mcp`    |
| MCP tools          | `mcp_server/tools.py`             | `@mcp.tool` definitions; formats results as markdown  |
| Service            | `src/services/content_service.py` | Caches loaded items, delegates filtering              |
| Domain logic       | `src/core/content_loader.py`      | Reads `content/**/*.md`, validates frontmatter         |
|                    | `src/core/content_filter.py`      | Pure filtering — no I/O                               |
| Models             | `src/models/content.py`           | `ContentMeta`, `ContentItem`, `ContentType` enum      |
| Auth               | `src/utils/auth.py`               | `APIKeyMiddleware` — checks `X-API-Key`               |
| Config             | `config/settings.py`              | `pydantic-settings` Settings (env-driven)             |

## Coding Rules

1. **Python 3.11+. Type hints on every function signature.** No
   `# type: ignore` without a justifying comment.
2. **Pydantic v2 only.** Use `BaseModel`, `ConfigDict`, `model_dump()`.
   No v1 patterns (`.dict()`, `Config` class).
3. **pydantic-settings v2 for config.** `SettingsConfigDict(env_file=".env",
   extra="ignore", populate_by_name=True)`.
4. **No business logic in the transport layer.** `mcp_server/` calls into
   `src/services/`; services call into `src/core/`. Never reverse this.
5. **No I/O in `src/core/content_filter.py`** — it must remain a pure module.
6. **No new top-level dependencies without updating both `pyproject.toml`
   and `requirements.txt`.**
7. **Logging via `src/utils/logger.get_logger(__name__)`.** No bare `print`.
8. **Never log secrets.** `X-API-Key`, tokens, passwords are forbidden in
   log messages.

## Content File Rules

Every file under `content/<category>/<type>/<id>.md` MUST have this
frontmatter:

```yaml
---
id: kebab-case-globally-unique
title: Human Readable Title
type: skill        # skill | instruction | prompt | policy | rule
category: python   # python | ansible | terraform | docker | kubernetes | cicd | general
tags:
  - python         # first tag must match category
  - <more tags>
version: "1.0"     # always quoted (string)
---
```

- `id` must be unique across the entire `content/` tree.
- `category` must equal the parent folder under `content/`.
- `type` (singular) must correspond to the `<type>` folder
  (`skill` → `skills/`, `instruction` → `instructions/`, etc.).
- Body must be useful, real content (examples, rules, diagrams) — never
  placeholders.

## Adding a New MCP Tool

1. Implement the function in `mcp_server/tools.py` decorated with
   `@mcp.tool(...)`. Always set
   `annotations={"readOnlyHint": True, "destructiveHint": False}` —
   this server is read-only.
2. Accept primitive parameters or `list[str]` only. Avoid pydantic models
   as arguments (MCP clients pass JSON).
3. Return a `str` formatted as markdown. Use the existing helpers
   (`_format_item`, `_format_meta_table`) for consistency.
4. Add at least one unit test under `tests/` that exercises the underlying
   service call.
5. Update the **MCP Tools** table in `README.md`.

## Testing

- Run `poetry run pytest -v` before every commit.
- Tests must not depend on the real `content/` tree — use the
  `sample_content_dir` and `content_service` fixtures in
  `tests/conftest.py`.
- New service methods require unit tests; new tools require at least one
  test of the underlying service behaviour.
- Aim for ≥ 85% line coverage on `src/`.

## Key Commands

```bash
# Install
poetry install

# Run locally
poetry run python main.py

# Tests
poetry run pytest -v
poetry run pytest --cov=src --cov-report=term-missing

# Lint / format (if configured)
poetry run ruff check .
poetry run ruff format .

# Docker
docker compose up --build -d
docker compose logs -f mcp-server
docker compose down

# Regenerate requirements.txt
poetry export -f requirements.txt -o requirements.txt --without-hashes
```
