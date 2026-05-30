---
id: k8s-manifest-standards
title: Kubernetes Manifest Standards
type: skill
category: kubernetes
tags:
  - kubernetes
  - k8s
  - manifests
  - standards
  - skill
version: "1.0"
---

# Kubernetes Manifest Standards

## Rules

1. **Resource requests AND limits on every container.** Never omit either.
2. **Use namespaces** to separate environments and teams. The `default`
   namespace is forbidden in production.
3. **Label standards** — every resource must have:

   ```yaml
   labels:
     app.kubernetes.io/name: <app>
     app.kubernetes.io/version: "<semver>"
     app.kubernetes.io/component: <component>
     app.kubernetes.io/part-of: <product>
     environment: <dev|staging|prod>
   ```

4. **Liveness AND readiness probes** on every Deployment/StatefulSet pod.
5. **Deployment for stateless workloads, StatefulSet for stateful only.**
6. **ConfigMaps for non-sensitive config, Secrets for sensitive config.**
   Never hardcode either in pod specs.
7. **`imagePullPolicy: Always` in production** (combined with immutable tags).
8. **Rolling update strategy** with `maxSurge` and `maxUnavailable` tuned to
   match capacity headroom.

## Example Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hbiz-api
  namespace: hbiz-prod
  labels:
    app.kubernetes.io/name: hbiz-api
    app.kubernetes.io/version: "1.4.2"
    app.kubernetes.io/component: api
    app.kubernetes.io/part-of: hbiz
    environment: prod
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app.kubernetes.io/name: hbiz-api
  template:
    metadata:
      labels:
        app.kubernetes.io/name: hbiz-api
        app.kubernetes.io/version: "1.4.2"
        app.kubernetes.io/component: api
        app.kubernetes.io/part-of: hbiz
        environment: prod
    spec:
      serviceAccountName: hbiz-api
      automountServiceAccountToken: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        fsGroup: 1000
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: registry.hbiz.io/hbiz-api:1.4.2
          imagePullPolicy: Always
          ports:
            - containerPort: 8000
              name: http
          env:
            - name: ENVIRONMENT
              value: prod
          envFrom:
            - configMapRef:
                name: hbiz-api-config
            - secretRef:
                name: hbiz-api-secrets
          resources:
            requests:
              cpu: "100m"
              memory: "256Mi"
            limits:
              cpu: "500m"
              memory: "512Mi"
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
          livenessProbe:
            httpGet:
              path: /health
              port: http
            initialDelaySeconds: 15
            periodSeconds: 20
          readinessProbe:
            httpGet:
              path: /health
              port: http
            initialDelaySeconds: 5
            periodSeconds: 10
```
