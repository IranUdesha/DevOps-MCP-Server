---
id: python-coding-standards
title: Python Coding Standards
type: instruction
category: python
tags:
  - python
  - coding-standards
  - type-hints
  - logging
  - error-handling
version: "1.0"
---

# Python Coding Standards

Mandatory standards for every Python file at hBiz. Reviewed in PRs and enforced in CI.

## 1. Type hints on every signature

```python
# DO
def fetch_user(user_id: str) -> User:
    ...

# DON'T
def fetch_user(user_id):
    ...
```

## 2. Use `get_logger(__name__)` — never `print()`

```python
# DO
from src.utils.logger import get_logger
logger = get_logger(__name__)
logger.info("Fetched %d users", len(users))

# DON'T
print(f"Fetched {len(users)} users")
```

## 3. Pydantic v2 for all data models

```python
# DO
from pydantic import BaseModel

class User(BaseModel):
    id: str
    email: str

# DON'T
class User:
    def __init__(self, id, email):
        self.id = id
        self.email = email
```

## 4. Never bare `except:`

```python
# DO
try:
    do_thing()
except ValueError as exc:
    logger.error("Bad value: %s", exc, exc_info=True)
    raise

# DON'T
try:
    do_thing()
except:
    pass
```

## 5. Always `exc_info=True` at ERROR before re-raising

```python
# DO
except KeyVaultError as exc:
    logger.error("Key Vault lookup failed: %s", exc, exc_info=True)
    raise

# DON'T
except KeyVaultError as exc:
    logger.error(f"Key Vault lookup failed: {exc}")
    raise
```

## 6. Google-style docstrings on public classes and methods

```python
def export_report(report_id: str, target: Path) -> None:
    """Write the rendered report to disk.

    Args:
        report_id: Unique report identifier.
        target: Destination path. Parent directories must already exist.

    Raises:
        ReportNotFoundError: If `report_id` does not exist.
    """
```

## 7. f-strings in application code, `%` style in log calls

```python
# DO
greeting = f"Hello, {name}!"
logger.info("User %s logged in", name)  # deferred formatting

# DON'T
logger.info(f"User {name} logged in")   # formats even when log level disabled
```

## 8. Domain exceptions only

All exceptions raised from `src/` must derive from a class in `src/core/exceptions.py`.
Raw `Exception`, `RuntimeError`, etc. are forbidden in business code.
