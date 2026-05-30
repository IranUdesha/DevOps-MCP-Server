---
id: ansible-role-structure
title: Ansible Role Directory Structure
type: skill
category: ansible
tags:
  - ansible
  - roles
  - structure
  - skill
version: "1.0"
---

# Ansible Role Directory Structure

Every Ansible role at hBiz follows the standard layout produced by
`ansible-galaxy role init`. Adding or removing directories is not permitted —
keep unused ones empty rather than dropping them.

## Standard layout

```
roles/<role_name>/
├── tasks/
│   └── main.yml          # Primary task list. Use import_tasks for sub-files.
├── handlers/
│   └── main.yml          # Handlers triggered by `notify`.
├── defaults/
│   └── main.yml          # Default vars — lowest precedence. Always define here.
├── vars/
│   └── main.yml          # Role-internal vars — higher precedence, not for operators.
├── templates/            # Jinja2 templates (*.j2).
├── files/                # Static files copied unchanged.
├── meta/
│   └── main.yml          # Dependencies, galaxy metadata, supported platforms.
├── molecule/             # Molecule test scenarios.
└── README.md             # Role purpose, variables, example play.
```

## What goes where

| Path | Content |
|------|---------|
| `tasks/main.yml` | Entry list of tasks. Split large roles into `tasks/install.yml`, `tasks/configure.yml` then `import_tasks` from `main.yml`. |
| `handlers/main.yml` | Service restart/reload handlers. Idempotent. |
| `defaults/main.yml` | All user-overridable variables with safe defaults. **Every** variable used by the role must appear here. |
| `vars/main.yml` | Constants the operator should not override (e.g. package names per OS family). |
| `templates/` | Jinja2 templates ending in `.j2`. Render with `ansible.builtin.template`. |
| `files/` | Static files used by `ansible.builtin.copy`. |
| `meta/main.yml` | `dependencies:` list, `galaxy_info:` block with `platforms`, `min_ansible_version`. |

## Example — `nginx` role

```
roles/nginx/
├── tasks/
│   ├── main.yml          # imports install.yml, configure.yml, service.yml
│   ├── install.yml
│   ├── configure.yml
│   └── service.yml
├── handlers/
│   └── main.yml          # restart nginx, reload nginx
├── defaults/
│   └── main.yml          # nginx_port: 80, nginx_worker_processes: auto, ...
├── vars/
│   └── main.yml          # nginx_package_name per OS family
├── templates/
│   ├── nginx.conf.j2
│   └── site.conf.j2
├── files/
│   └── 50x.html
├── meta/
│   └── main.yml
└── README.md
```
