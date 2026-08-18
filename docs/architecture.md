# Edge API Gateway Architecture

The Gateway operates on the principle of **Stateless Zero-Trust Edge Networking**.

To minimize latency for tens of thousands of IoT Edge Nodes, the API Gateway does *not* make a network call to the Identity Provider (`edge-security`) on every single request to validate tokens. Instead, it relies on cryptographic verification of the HS256 JWT signature locally in memory. If the signature matches, the request is authorized and proxied down to the internal network.

---

## High-Level Design (HLD)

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

### Routing Logic
The proxy engine maintains an internal `SERVICE_REGISTRY`:
- `/api/v1/auth` -> `http://edge-security:8001`
- `/api/v1/keys` -> `http://edge-security:8001`
- `/api/v1/fleet` -> `http://edge-management:8000`
- `/api/v1/telemetry` -> `http://edge-observability:8002`

---

## Low-Level Design (LLD) - Proxy Execution Flow

This sequence diagram details how the FastAPI dependency injection chain halts invalid requests before they ever hit the async `httpx` reverse proxy layer.

```mermaid
sequenceDiagram
    autonumber
    
    participant Client as Edge Node
    participant Auth as Gateway Auth Middleware
    participant Proxy as Gateway Proxy Engine
    participant Backend as Downstream Microservice
    
    Client->>Auth: POST /api/v1/telemetry/metrics (JWT in Header)
    Note over Auth: Verify JWT signature locally
    
    alt Invalid Signature
        Auth-->>Client: 401 Unauthorized
    else Valid Signature
        Auth->>Proxy: Forward authorized request Context
        Note over Proxy: Look up internal IP in SERVICE_REGISTRY
        Proxy->>Backend: httpx.request()
        Backend-->>Proxy: 200 OK
        Proxy-->>Client: 200 OK
    end
```
