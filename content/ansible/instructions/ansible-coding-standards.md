---
id: ansible-coding-standards
title: Ansible Coding Standards
type: instruction
category: ansible
tags:
  - ansible
  - coding-standards
  - fqcn
  - idempotency
  - best-practices
version: "1.0"
---

# Ansible Coding Standards

## 1. Always use FQCN (Fully Qualified Collection Name)

```yaml
# DO
- name: Copy nginx config
  ansible.builtin.copy:
    src: nginx.conf
    dest: /etc/nginx/nginx.conf

# DON'T
- name: Copy nginx config
  copy:
    src: nginx.conf
    dest: /etc/nginx/nginx.conf
```

## 2. Name every single task — no unnamed tasks

```yaml
# DO
- name: Ensure nginx is installed
  ansible.builtin.package:
    name: nginx
    state: present

# DON'T
- ansible.builtin.package:
    name: nginx
    state: present
```

## 3. `become: true` at task level, not play level

```yaml
# DO
- name: Install nginx
  ansible.builtin.package:
    name: nginx
    state: present
  become: true

# DON'T  (play-wide privilege escalation)
- hosts: web
  become: true
  tasks:
    - ...
```

## 4. Never use `shell:` or `command:` when a module exists

```yaml
# DO
- name: Create user
  ansible.builtin.user:
    name: appuser
    state: present

# DON'T
- name: Create user
  ansible.builtin.command: useradd appuser
```

## 5. Use `block` / `rescue` / `always` for grouped error handling

```yaml
- name: Deploy app safely
  block:
    - name: Pull image
      community.docker.docker_image:
        name: myapp:latest
        source: pull
    - name: Start container
      community.docker.docker_container:
        name: myapp
        image: myapp:latest
        state: started
  rescue:
    - name: Notify on failure
      ansible.builtin.debug:
        msg: "Deployment failed — rolling back"
  always:
    - name: Cleanup tmp
      ansible.builtin.file:
        path: /tmp/deploy
        state: absent
```

## 6. Variable naming — snake_case, prefixed with role name

```yaml
# DO
nginx_port: 80
nginx_worker_processes: auto

# DON'T
port: 80
WorkerProcesses: auto
```

## 7. Tags on all tasks

Minimum: role name + action category (`install`, `configure`, `service`).

```yaml
- name: Install nginx package
  ansible.builtin.package:
    name: nginx
    state: present
  tags:
    - nginx
    - install
```

## 8. No inline vault encryption — use vault files

Encrypt entire files with `ansible-vault encrypt group_vars/prod/vault.yml`.
Inline `!vault |` blocks scattered across playbooks are forbidden.
