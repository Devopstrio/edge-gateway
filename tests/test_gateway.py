import jwt
import pytest
from httpx import ASGITransport, AsyncClient

from edgegateway.main import app

# We use the mock token for testing the JWT auth middleware
JWT_SECRET = "super-secret-zero-trust-key-for-dev"
VALID_TOKEN = jwt.encode({"sub": "test-node", "role": "edge"}, JWT_SECRET, algorithm="HS256")
INVALID_TOKEN = jwt.encode({"sub": "test-node"}, "wrong-secret", algorithm="HS256")

@pytest.mark.asyncio
async def test_health_check_public() -> None:
    # The health check is a public route, should not require auth
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "gateway_healthy"}

@pytest.mark.asyncio
async def test_missing_auth_header() -> None:
    # A private route should be blocked if no auth header is present
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/api/v1/telemetry/metrics", json={})
        assert resp.status_code == 401
        assert resp.json()["detail"] == "Missing Bearer token"

@pytest.mark.asyncio
async def test_invalid_auth_token() -> None:
    # A private route should be blocked if the token signature is invalid
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post(
            "/api/v1/telemetry/metrics", 
            json={},
            headers={"Authorization": f"Bearer {INVALID_TOKEN}"}
        )
        assert resp.status_code == 401
        assert resp.json()["detail"] == "Invalid authentication credentials"

# Testing the proxy logic requires a mock backend (pytest-httpx or respx).
# For now, we test that the gateway rejects a request to an unknown route.
@pytest.mark.asyncio
async def test_unknown_route_proxy() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get(
            "/api/v1/unknown_service",
            headers={"Authorization": f"Bearer {VALID_TOKEN}"}
        )
        assert resp.status_code == 404
        assert resp.json()["detail"] == "Route not found in API Gateway"
