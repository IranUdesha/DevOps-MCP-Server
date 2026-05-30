"""Application configuration loaded from environment variables."""
from enum import Enum
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    """Runtime environment identifiers."""

    LOCAL = "local"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """Strongly-typed settings sourced from environment / .env file."""

    # Runtime
    environment: Environment = Field(default=Environment.LOCAL, alias="ENVIRONMENT")

    # Server
    mcp_host: str = Field(default="0.0.0.0", alias="MCP_HOST")
    mcp_port: int = Field(default=8000, alias="MCP_PORT")
    mcp_server_name: str = Field(
        default="DevOps MCP Server", alias="MCP_SERVER_NAME"
    )

    # Security — MCP_API_KEY is required with no default
    mcp_api_key: str = Field(alias="MCP_API_KEY")

    # Content
    content_dir: str = Field(default="content", alias="CONTENT_DIR")

    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        alias="LOG_FORMAT",
    )
    log_file_enabled: bool = Field(default=False, alias="LOG_FILE_ENABLED")
    log_file_path: str = Field(default="logs/mcp_logs.log", alias="LOG_FILE_PATH")
    log_file_max_bytes: int = Field(default=10485760, alias="LOG_FILE_MAX_BYTES")  # 10 MB
    log_file_backup_count: int = Field(default=5, alias="LOG_FILE_BACKUP_COUNT")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
