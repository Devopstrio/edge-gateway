from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import structlog
import uvicorn
from fastapi import FastAPI

from edgegateway.api.router import gateway_router
from edgegateway.core.proxy import http_client

logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup: 
    logger.info("Edge API Gateway starting up...")
    yield
    # Shutdown: Close the global HTTPX client connection pool
    logger.info("Edge API Gateway shutting down, closing connection pools...")
    await http_client.aclose()

app = FastAPI(
    title="Edge API Gateway",
    description="High-Performance Reverse Proxy for Edge Microservices",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "gateway_healthy"}

# Mount the catch-all proxy router
app.include_router(gateway_router)

def start() -> None:
    uvicorn.run("edgegateway.main:app", host="0.0.0.0", port=8000, reload=True)

if __name__ == "__main__":
    start()
