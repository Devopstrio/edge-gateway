<div align="center">
  <img src="https://raw.githubusercontent.com/Devopstrio/.github/main/assets/Browser_logo.png" alt="Devopstrio Logo" height="60">
</div>

<h1 align="center">Edge API Gateway</h1>

<p align="center">
  <strong>The High-Performance Reverse Proxy for the Edge AI Ecosystem</strong>
</p>

---

## 1. Executive Summary

**Edge API Gateway** acts as the singular front-door ingress point for all Edge Nodes in the DevopsTrio ecosystem. 

Instead of Edge Nodes managing complex networking rules and opening outbound connections to multiple backend microservices (`edge-management`, `edge-security`, `edge-observability`), they point exclusively to this Gateway. 

The Gateway inspects the traffic, validates the stateless JWT signatures to enforce zero-trust security locally, and then dynamically proxies the HTTP request down to the correct internal Docker service utilizing `httpx` connection pooling.

👉 **[View the Detailed HLD, LLD, and Routing Flows in the Documentation](docs/architecture.md)**

---

## 2. High-Level Architecture (HLD)

<div align="center">
  <img src="docs/architecture.jpg" alt="Edge Gateway Architecture" width="800">
</div>

```mermaid
graph TD
    classDef highContrast fill:#f4f4f4,stroke:#333,stroke-width:2px,color:#000000;
    
    Client[Edge Nodes]:::highContrast
    Gateway[Edge API Gateway]:::highContrast
    
    Security[Edge Security]:::highContrast
    Management[Edge Management]:::highContrast
    Observability[Edge Observability]:::highContrast
    
    Client -->|All HTTP Traffic| Gateway
    
    Gateway -->|/api/v1/auth| Security
    Gateway -->|/api/v1/fleet| Management
    Gateway -->|/api/v1/telemetry| Observability
```

---

## 3. Deployment

To spin up the Gateway and mock out the internal network routing, use Docker Compose:

```bash
docker-compose up -d --build
```
