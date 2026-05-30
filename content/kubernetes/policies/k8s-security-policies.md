---
id: k8s-security-policies
title: Kubernetes Security Policies
type: policy
category: kubernetes
tags:
  - kubernetes
  - k8s
  - security
  - policy
  - rbac
  - network-policy
version: "1.0"
---

# Kubernetes Security Policies

## Rules

1. **No privileged containers.** `securityContext.privileged: false` is
   mandatory and enforced by admission policy.
2. **Pod Security Standards at `restricted` or `baseline`** per namespace —
   never `privileged`.

   ```yaml
   apiVersion: v1
   kind: Namespace
   metadata:
     name: hbiz-prod
     labels:
       pod-security.kubernetes.io/enforce: restricted
       pod-security.kubernetes.io/enforce-version: latest
   ```

3. **`allowPrivilegeEscalation: false`** in every container `securityContext`.
4. **Run as non-root:** `runAsNonRoot: true`, `runAsUser >= 1000`.
5. **Read-only root filesystem:** `readOnlyRootFilesystem: true` wherever the
   app does not need to write to its own image.
6. **NetworkPolicies are mandatory in production namespaces.** Start with a
   `default-deny-all` and explicitly allow only the flows you need.

   ```yaml
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: default-deny-all
     namespace: hbiz-prod
   spec:
     podSelector: {}
     policyTypes: [Ingress, Egress]
   ```

7. **RBAC — least privilege.** Never bind workload service accounts to
   `cluster-admin`. Prefer Roles over ClusterRoles. Audit bindings monthly.
8. **No auto-mounted service account tokens** unless the pod actually calls the
   Kubernetes API:

   ```yaml
   spec:
     automountServiceAccountToken: false
   ```

9. **Secrets encryption at rest must be enabled** on the cluster
   (`EncryptionConfiguration` referencing an envelope provider like Azure Key
   Vault or AWS KMS).

## Recommended controls

- OPA Gatekeeper or Kyverno admission policies enforcing the above
- ImagePolicyWebhook restricting pulls to trusted registries only
- Falco for runtime threat detection
- Regular cluster CIS benchmark scans
