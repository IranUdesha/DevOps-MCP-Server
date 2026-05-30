"""Domain exception hierarchy for the hBiz-DevOps MCP Server."""


class MCPServerError(Exception):
    """Base exception for this project."""


class ContentNotFoundError(MCPServerError):
    """Content item with the given ID does not exist."""


class ContentLoadError(MCPServerError):
    """Failed to load or parse a content file (bad frontmatter, missing fields, etc.)."""


class AuthenticationError(MCPServerError):
    """Invalid or missing API key."""


class ConfigurationError(MCPServerError):
    """Required configuration is missing or invalid."""
