---
id: docker-security-policy
title: Docker Security Policy
type: policy
category: docker
tags:
  - docker
  - security
  - policy
  - non-root
  - secrets
version: "1.0"
---

# Docker Security Policy

## Rules

1. **Never run containers as root.** A `USER` directive with UID ≥ 1000 is
   mandatory in every Dockerfile. Images failing this check are blocked at the
   registry.
2. **Scan all images with Trivy before pushing to the registry.**

   ```bash
   trivy image --exit-code 1 --severity HIGH,CRITICAL <image>:<tag>
   ```

   The pipeline must fail on any HIGH or CRITICAL finding.
3. **No secrets in `ENV` instructions, build args, or image layers.**
   Use runtime environment variables, mounted secrets (`--secret`), or a secret
   manager (Key Vault, AWS Secrets Manager). Build secrets must be passed via
   `--mount=type=secret`, never as `--build-arg`.
4. **Use a read-only root filesystem where possible.**

   ```bash
   docker run --read-only --tmpfs /tmp myapp:1.0
   ```

5. **Minimal base images only:** `-slim`, `-alpine`, or distroless. No `:full`,
   `:devel`, or distribution-default tags.
6. **No SSH server inside containers.** Use `docker exec` / `kubectl exec` for
   troubleshooting.
7. **Image tags must be immutable in production.** Use a version tag or digest
   (`@sha256:...`). `:latest` is forbidden in production compose / k8s manifests.
8. **All container registries require authentication.** No public anonymous
   pulls in production. Registries must enforce vulnerability scanning at push.

## Recommended pipeline guardrails

```yaml
- script: |
    docker build -t $IMAGE:$TAG .
    trivy image --exit-code 1 --severity HIGH,CRITICAL $IMAGE:$TAG
    docker run --rm $IMAGE:$TAG whoami | grep -v '^root$'
  displayName: "Build, scan, and verify non-root user"
```
