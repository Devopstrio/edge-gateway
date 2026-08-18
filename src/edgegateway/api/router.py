from fastapi import APIRouter, Depends, Request, Response

from edgegateway.core.auth import authenticate_request
from edgegateway.core.proxy import forward_request

gateway_router = APIRouter()

# The catch-all route for the API Gateway
# It enforces the `authenticate_request` dependency globally for all requests hitting this router.
@gateway_router.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"])
async def catch_all_proxy(
    request: Request, 
    path: str,
    _auth: None = Depends(authenticate_request)
) -> Response:
    # The path variable from fastapi strips the leading slash, so we add it back.
    full_path = f"/{path}"
    return await forward_request(request, full_path)
