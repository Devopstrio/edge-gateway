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

---

## 4. Core Features & Routes

### Stateless JWT Authentication Middleware
The API Gateway doesn't make an expensive network hop to the IDP on every request. It parses the `Authorization: Bearer <TOKEN>` header and cryptographically verifies the `HS256` signature instantly in memory. If invalid, it returns `401 Unauthorized` before the proxy engine is even invoked.

### Global Path Routing
The Catch-All API router forwards paths via `httpx.AsyncClient` connection pools directly to the backing service.

* **`/api/v1/auth/*`** → Proxied to **`edge-security`** (Node Provisioning & Authentication)
* **`/api/v1/keys/*`** → Proxied to **`edge-security`** (API Keys)
* **`/api/v1/fleet/*`** → Proxied to **`edge-management`** (Desired State Configurations)
* **`/api/v1/telemetry/*`** → Proxied to **`edge-observability`** (Metrics and Logs)
* **`/metrics`** → Proxied to **`edge-observability`** (Prometheus Cloud Scraper Endpoint)

---

## 5. Development & CI/CD

This repository enforces strict CI compliance.
To run the checks locally:

```bash
# Format and sort imports
ruff check . --fix

# Static Type Checking
mypy src/ tests/

# Test Suite with Coverage
pytest tests/ -v --cov=src
```
