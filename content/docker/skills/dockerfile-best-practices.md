---
id: dockerfile-best-practices
title: Dockerfile Best Practices
type: skill
category: docker
tags:
  - docker
  - dockerfile
  - best-practices
  - multi-stage
  - skill
version: "1.0"
---

# Dockerfile Best Practices

## Rules

1. **Multi-stage builds always.** Separate `builder` and `runtime` stages so
   compilers and dev tooling never ship to production.
2. **Pin base image versions.** `python:3.11-slim`, never `python:latest`.
3. **Run as non-root.** Create an app user with a specific UID (≥ 1000).
4. **Use `COPY`, not `ADD`,** unless you need tar auto-extraction or a URL.
5. **`.dockerignore` is mandatory.** Exclude `.git`, `__pycache__`, `.env`,
   `tests/`, `docs/`, `*.md`.
6. **Layer caching:** copy dependency manifest first, install, then copy source.
7. **Combine related `RUN` commands** with `&&` to reduce layers.
8. **Always set `WORKDIR`** explicitly.
9. **Define a `HEALTHCHECK`.**

## Annotated example — Python FastAPI / uvicorn

```dockerfile
# ─── Stage 1: builder ──────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

# System build deps (only in builder stage)
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency manifest FIRST to maximise layer caching
COPY requirements.txt .

# Install into an isolated prefix we can copy into the runtime stage
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ─── Stage 2: runtime ──────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

WORKDIR /app

# Runtime-only system packages
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl \
    && rm -rf /var/lib/apt/lists/*

# Copy installed Python packages from builder
COPY --from=builder /install /usr/local

# Copy application source last — changes most often
COPY . .

# Create non-root user with a stable UID
RUN useradd --create-home --uid 1000 appuser \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -fsS http://localhost:8000/health || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```
