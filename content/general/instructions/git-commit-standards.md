---
id: general-git-commit-standards
title: Git Commit Standards
type: instruction
category: general
tags:
  - general
  - git
  - commits
  - conventional-commits
  - instructions
version: "1.0"
---

# Git Commit Standards

## Format — Conventional Commits

```
<type>(<scope>): <short summary>

<body>

<footer>
```

### Types

| Type       | Use for                                                      |
|------------|--------------------------------------------------------------|
| `feat`     | A new user-facing feature                                    |
| `fix`      | A bug fix                                                    |
| `docs`     | Documentation-only changes                                   |
| `style`    | Formatting, missing semicolons (no code-behaviour change)    |
| `refactor` | Code change that neither fixes a bug nor adds a feature      |
| `perf`     | Performance improvement                                      |
| `test`     | Adding or fixing tests                                       |
| `build`    | Build system or external dependencies                        |
| `ci`       | CI configuration files and scripts                           |
| `chore`    | Maintenance tasks that don't affect src or tests             |
| `revert`   | Reverts a previous commit                                    |

### Rules

1. **Summary line**: ≤ 72 chars, imperative mood ("add", not "added").
2. **No period** at the end of the summary line.
3. **Scope is optional** but recommended; use the affected module/component.
4. **Body** explains *what* and *why*, not *how*. Wrap at 72 chars. Separated
   from summary by one blank line.
5. **Breaking changes** use `!` after the type/scope and an explanatory
   `BREAKING CHANGE:` footer:

   ```
   feat(api)!: drop support for API v1

   BREAKING CHANGE: clients must migrate to v2; v1 endpoints removed.
   ```

6. **Issue references** in footer: `Closes #123`, `Refs JIRA-456`.
7. **One logical change per commit.** Squash WIP commits before merging.
8. **Sign-off (`-s`)** required for contributions to OSS / regulated repos.

### Examples

```
feat(auth): add API key middleware

Adds Starlette middleware that validates X-API-Key against MCP_API_KEY
and returns 401 for missing or invalid keys. /health remains public.

Closes #42
```

```
fix(loader): coerce frontmatter version to string

YAML parses 1.0 as float and 1 as int. ContentMeta.version is typed as
str, so coerce in the loader to avoid pydantic ValidationError.
```
