import httpx
import structlog
from fastapi import HTTPException, Request, Response

logger = structlog.get_logger()

# In a production environment, these would be loaded from Consul or env vars.
# For this ecosystem, we map the path prefixes to the internal docker-compose service names.
SERVICE_REGISTRY = {
    "/api/v1/auth": "http://edge-security:8001",
    "/api/v1/keys": "http://edge-security:8001",
    "/api/v1/fleet": "http://edge-management:8000",
    "/api/v1/telemetry": "http://edge-observability:8002",
    "/metrics": "http://edge-observability:8002"
}

# Use a global async client with connection pooling for high-throughput proxying
http_client = httpx.AsyncClient(timeout=30.0)

async def forward_request(request: Request, path: str) -> Response:
    # Find matching backend service
    backend_url = None
    for prefix, internal_url in SERVICE_REGISTRY.items():
        if path.startswith(prefix):
            backend_url = internal_url
            break
            
    if not backend_url:
        logger.warning("No backend route found", path=path)
        raise HTTPException(status_code=404, detail="Route not found in API Gateway")

    # Construct the full internal URL
    target_url = f"{backend_url}{path}"
    if request.url.query:
        target_url = f"{target_url}?{request.url.query}"

    # Extract body and headers
    body = await request.body()
    headers = dict(request.headers)
    
    # Strip host header so httpx uses the target host
    headers.pop("host", None)
    
    # Forward the request
    try:
        resp = await http_client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            content=body,
        )
    except httpx.RequestError as exc:
        logger.error("Backend service unreachable", target_url=target_url, error=str(exc))
        raise HTTPException(status_code=502, detail="Bad Gateway: Backend service unreachable") from exc

    # Return the response exactly as it came from the backend
    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers=dict(resp.headers)
    )
