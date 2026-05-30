---
id: ansible-idempotency
title: Ansible Idempotency Policy
type: policy
category: ansible
tags:
  - ansible
  - idempotency
  - policy
  - testing
version: "1.0"
---

# Ansible Idempotency Policy

## Rules

1. **Every task must be idempotent.** Running a playbook twice must produce
   identical end state and the second run must report **zero** `changed=` tasks.
2. **Use `changed_when: false` for tasks that always run but make no change.**

   ```yaml
   - name: Check service status
     ansible.builtin.command: systemctl status nginx
     register: nginx_status
     changed_when: false
   ```

3. **Use `changed_when` with explicit conditions for tasks where you control
   change detection.**

   ```yaml
   - name: Reload application config
     ansible.builtin.command: app-cli reload
     register: reload_result
     changed_when: "'reloaded' in reload_result.stdout"
   ```

4. **Use `failed_when` for custom failure conditions.**

   ```yaml
   - name: Verify deployment health
     ansible.builtin.uri:
       url: http://localhost:8080/health
     register: health
     failed_when: health.status != 200 or health.json.status != 'healthy'
   ```

5. **Always run `--check --diff` against staging before applying to production.**

   ```bash
   ansible-playbook -i inventory/prod site.yml --check --diff
   ```

6. **`ansible-lint` runs in CI and must pass with zero errors.** Warnings should
   be tracked and burned down.
7. **Idempotency is tested in CI:**

   ```bash
   ansible-playbook -i inventory/test site.yml          # First run
   ansible-playbook -i inventory/test site.yml | tee run2.log
   grep -E 'changed=[1-9]' run2.log && exit 1 || exit 0
   ```

8. **Never use `creates:` as a substitute for proper idempotency.** It hides
   real change detection. Use the appropriate module (`package`, `file`,
   `lineinfile`, etc.) that knows how to be idempotent natively.
