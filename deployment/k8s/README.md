# Kubernetes Manifests Placeholder — Eco-Loop Platform

> **Production Kubernetes manifests for deploying the platform on K8s clusters (EKS, GKE, AKS, or local Minikube/Kind).**

---

## Planned Directory Structure

```
deployment/k8s/
├── namespace.yaml
├── deployments/
│   ├── api-gateway.yaml
│   ├── simulation-service.yaml
│   ├── agent-service.yaml
│   ├── analytics-service.yaml
│   └── dashboard.yaml
├── statefulsets/
│   ├── redis.yaml
│   ├── postgres-sim.yaml
│   ├── postgres-agent.yaml
│   └── postgres-analytics.yaml
├── services/
│   ├── gateway-svc.yaml
│   ├── simulation-svc.yaml
│   ├── agent-svc.yaml
│   ├── analytics-svc.yaml
│   └── dashboard-svc.yaml
├── ingress/
│   └── ingress.yaml
├── configmaps/
│   ├── simulation-config.yaml
│   └── agent-config.yaml
├── secrets/
│   └── db-secrets.yaml
├── pvc/
│   ├── idf-files-pvc.yaml
│   └── db-pvcs.yaml
└── hpa/
    ├── analytics-hpa.yaml
    └── gateway-hpa.yaml
```

Manifest generation will occur after service core business logic implementations are validated.
