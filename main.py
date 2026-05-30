"""Entry point: wire settings + logger, build the ASGI app, run uvicorn."""
import sys

import uvicorn

from config.settings import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def main() -> int:
    try:
        settings = get_settings()
        logger.info(
            "Starting %s in %s environment",
            settings.mcp_server_name,
            settings.environment.value,
        )
        logger.info("Binding to %s:%s", settings.mcp_host, settings.mcp_port)

        from mcp_server.app import create_app

        app = create_app()

        uvicorn.run(
            app,
            host=settings.mcp_host,
            port=settings.mcp_port,
            log_level=settings.log_level.lower(),
        )
        return 0
    except Exception as exc:
        logger.error("Server failed to start: %s", exc, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
