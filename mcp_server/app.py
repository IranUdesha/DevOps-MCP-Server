"""ASGI application assembly: FastMCP Streamable HTTP + auth middleware + /health."""
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

from config.settings import get_settings
from mcp_server.tools import mcp
from src.utils.auth import APIKeyMiddleware
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def health_endpoint(request: Request) -> JSONResponse:
    """Unauthenticated liveness probe."""
    return JSONResponse(
        {
            "status": "healthy",
            "server": "hBiz-DevOps MCP Server",
            "version": "1.0.0",
        }
    )


def create_app() -> Starlette:
    """Build the outer Starlette ASGI app that hosts FastMCP and /health."""
    settings = get_settings()

    # FastMCP Streamable HTTP ASGI sub-application.
    mcp_asgi = mcp.streamable_http_app()

    app = Starlette(
        routes=[
            Route("/health", endpoint=health_endpoint),
            Mount("/mcp", app=mcp_asgi),
        ],
        middleware=[
            Middleware(APIKeyMiddleware, api_key=settings.mcp_api_key),
        ],
        # Forward FastMCP's lifespan so its session manager starts/stops cleanly.
        lifespan=mcp_asgi.router.lifespan_context,
    )

    logger.info("ASGI app assembled. MCP endpoint: /mcp  Health: /health")
    return app
