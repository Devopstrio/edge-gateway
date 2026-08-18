import os
from typing import Any

import jwt
import structlog
from fastapi import HTTPException, Request

logger = structlog.get_logger()

# We use the same JWT_SECRET as edge-security to do local, stateless verification.
# In a true zero-trust enterprise architecture, the gateway might query the IDP directly, 
# but for latency reasons at the edge, stateless JWT signature verification is preferred.
JWT_SECRET = os.getenv("JWT_SECRET", "super-secret-zero-trust-key-for-dev")
ALGORITHM = "HS256"

# Routes that are completely public (e.g., getting a token, health checks)
PUBLIC_PATHS = [
    "/api/v1/auth/token",
    "/api/v1/auth/verify",
    "/health",
    "/metrics"
]

def verify_jwt_token(token: str) -> dict[str, Any]:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired") from None
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials") from None

async def authenticate_request(request: Request) -> None:
    # 1. Bypass public paths
    if request.url.path in PUBLIC_PATHS:
        return
        
    # 2. Extract Authorization Header
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        logger.warning("Missing or invalid Authorization header", path=request.url.path)
        raise HTTPException(status_code=401, detail="Missing Bearer token")
        
    # 3. Verify Signature Local
    token = auth_header.split(" ")[1]
    payload = verify_jwt_token(token)
    
    # 4. Inject decoded context into request state for downstream use if needed
    request.state.node_id = payload.get("sub")
    request.state.role = payload.get("role")
